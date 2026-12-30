import logging

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.tokens import default_token_generator
from django.db import transaction
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework_simplejwt.tokens import RefreshToken

from apps.audit.services import AuditService
from common.exceptions import DomainValidationError
from common.permissions import RoleCodes

from .models import Department, Role, User

logger = logging.getLogger(__name__)


class AuthService:
    @staticmethod
    @transaction.atomic
    def register_user(*, validated_data: dict, request=None) -> User:
        email = validated_data["email"].lower().strip()
        if User.objects.filter(email=email).exists():
            raise DomainValidationError("An account with this email already exists.")
        role_code = validated_data.pop("role_code", RoleCodes.RECEPTIONIST)
        if role_code in {RoleCodes.SUPER_ADMIN, RoleCodes.HOSPITAL_ADMIN}:
            role_code = RoleCodes.RECEPTIONIST
        role = Role.objects.filter(code=role_code).first()
        department_id = validated_data.pop("department_id", None)
        department = Department.objects.filter(id=department_id).first() if department_id else None
        password = validated_data.pop("password")
        user = User.objects.create_user(
            email=email,
            password=password,
            role=role,
            department=department,
            **validated_data,
        )
        AuditService.log(
            action="USER_REGISTER",
            resource_type="User",
            resource_id=str(user.id),
            user=user,
            request=request,
        )
        return user

    @staticmethod
    def login_user(*, email: str, password: str, request=None) -> dict:
        email_norm = (email or "").lower().strip()
        user_obj = (
            User.objects.select_related("role", "department")
            .filter(email=email_norm, is_deleted=False)
            .first()
        )
        if user_obj and user_obj.is_locked:
            AuditService.log(
                action="USER_LOGIN_LOCKED",
                resource_type="User",
                resource_id=str(user_obj.id),
                user=user_obj,
                request=request,
                outcome="DENIED",
            )
            raise DomainValidationError(
                "Account temporarily locked due to repeated failed login attempts."
            )
        user = authenticate(request=request, username=email_norm, password=password)
        if not user or not user.is_active or user.is_deleted:
            if user_obj:
                user_obj.record_failed_login(
                    max_attempts=getattr(settings, "LOGIN_MAX_FAILED_ATTEMPTS", 5),
                    lockout_minutes=getattr(settings, "LOGIN_LOCKOUT_MINUTES", 15),
                )
            AuditService.log(
                action="USER_LOGIN_FAILED",
                resource_type="User",
                resource_id=str(user_obj.id) if user_obj else "",
                request=request,
                outcome="FAILURE",
                metadata={"email": email_norm},
            )
            raise DomainValidationError("Invalid email or password.")
        user.reset_failed_logins()
        user.last_login = timezone.now()
        user.save(update_fields=["last_login"])
        refresh = RefreshToken.for_user(user)
        refresh["role"] = user.role.code if user.role else ""
        refresh["email"] = user.email
        AuditService.log(
            action="USER_LOGIN",
            resource_type="User",
            resource_id=str(user.id),
            user=user,
            request=request,
        )
        return {
            "user": user,
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }

    @staticmethod
    def logout_user(*, user, refresh_token: str | None, request=None):
        if refresh_token:
            try:
                RefreshToken(refresh_token).blacklist()
            except Exception as exc:
                logger.warning("Refresh token blacklist skipped during logout: %s", type(exc).__name__)
        AuditService.log(
            action="USER_LOGOUT",
            resource_type="User",
            resource_id=str(user.id) if user else "",
            user=user,
            request=request,
        )

    @staticmethod
    def create_password_reset_payload(*, email: str, request=None) -> dict:
        user = User.objects.filter(
            email=email.lower().strip(), is_active=True, is_deleted=False
        ).first()
        payload = {
            "message": "If an account exists for that email, a password reset instruction has been issued."
        }
        if not user:
            return payload
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)
        AuditService.log(
            action="PASSWORD_RESET_REQUESTED",
            resource_type="User",
            resource_id=str(user.id),
            user=user,
            request=request,
        )
        if settings.DEBUG:
            payload["dev_reset_uid"] = uid
            payload["dev_reset_token"] = token
        return payload

    @staticmethod
    def confirm_password_reset(*, uid: str, token: str, new_password: str, request=None) -> None:
        try:
            user = User.objects.get(pk=force_str(urlsafe_base64_decode(uid)), is_deleted=False)
        except Exception as exc:
            raise DomainValidationError("Invalid password reset link.") from exc
        if not default_token_generator.check_token(user, token):
            raise DomainValidationError("Password reset token is invalid or expired.")
        user.set_password(new_password)
        user.reset_failed_logins()
        user.save()
        AuditService.log(
            action="PASSWORD_RESET_COMPLETED",
            resource_type="User",
            resource_id=str(user.id),
            user=user,
            request=request,
        )
