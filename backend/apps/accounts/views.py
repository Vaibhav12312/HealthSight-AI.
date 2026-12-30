from rest_framework import generics, status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenRefreshView

from apps.audit.services import AuditService
from common.permissions import IsSuperOrHospitalAdmin
from .models import Department, Permission, Role, User
from .serializers import (
    AdminUserCreateSerializer, DepartmentSerializer, LoginSerializer, LogoutSerializer,
    PasswordChangeSerializer, PasswordResetConfirmSerializer, PasswordResetRequestSerializer,
    PermissionSerializer, RegisterSerializer, RoleSerializer, UserSerializer,
)
from .services import AuthService


class RegisterView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        s = RegisterSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        user = AuthService.register_user(validated_data=s.validated_data, request=request)
        return Response({"success": True, "user": UserSerializer(user).data}, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    permission_classes = [AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"
    def post(self, request):
        s = LoginSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        result = AuthService.login_user(email=s.validated_data["email"], password=s.validated_data["password"], request=request)
        return Response({"success": True, "access": result["access"], "refresh": result["refresh"], "user": UserSerializer(result["user"]).data})


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        s = LogoutSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        AuthService.logout_user(user=request.user, refresh_token=s.validated_data.get("refresh"), request=request)
        return Response({"success": True, "message": "Logged out successfully."})


class CustomTokenRefreshView(TokenRefreshView):
    permission_classes = [AllowAny]


class MeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    def get_object(self):
        return self.request.user
    def update(self, request, *args, **kwargs):
        allowed = {"first_name", "last_name", "phone_number", "license_number"}
        s = self.get_serializer(self.get_object(), data={k: v for k, v in request.data.items() if k in allowed}, partial=True)
        s.is_valid(raise_exception=True)
        s.save()
        return Response({"success": True, "user": s.data})


class PasswordResetRequestView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        s = PasswordResetRequestSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        return Response({"success": True, **AuthService.create_password_reset_payload(email=s.validated_data["email"], request=request)})


class PasswordResetConfirmView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        s = PasswordResetConfirmSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        AuthService.confirm_password_reset(**s.validated_data, request=request)
        return Response({"success": True, "message": "Password reset successfully."})


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request):
        s = PasswordChangeSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        if not request.user.check_password(s.validated_data["old_password"]):
            return Response({"success": False, "error": {"message": "Current password is incorrect."}}, status=400)
        request.user.set_password(s.validated_data["new_password"])
        request.user.save()
        AuditService.log(action="PASSWORD_CHANGED", resource_type="User", resource_id=str(request.user.id), user=request.user, request=request)
        return Response({"success": True, "message": "Password changed successfully."})


class UserAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsSuperOrHospitalAdmin]
    filterset_fields = ["role", "department", "is_active"]
    search_fields = ["email", "first_name", "last_name", "license_number"]
    def get_queryset(self):
        return User.objects.select_related("role", "department").filter(is_deleted=False)
    def get_serializer_class(self):
        return AdminUserCreateSerializer if self.action == "create" else UserSerializer
    def perform_destroy(self, instance):
        instance.is_deleted = True
        instance.is_active = False
        instance.save(update_fields=["is_deleted", "is_active", "updated_at"])
        AuditService.log(action="ADMIN_USER_DEACTIVATE", resource_type="User", resource_id=str(instance.id), request=self.request)


class RoleViewSet(viewsets.ModelViewSet):
    queryset = Role.objects.prefetch_related("permissions").all()
    serializer_class = RoleSerializer
    permission_classes = [IsSuperOrHospitalAdmin]


class PermissionListView(generics.ListAPIView):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsSuperOrHospitalAdmin]
    pagination_class = None


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    def get_permissions(self):
        return [IsAuthenticated()] if self.action in ("list", "retrieve") else [IsSuperOrHospitalAdmin()]
    def perform_destroy(self, instance):
        instance.soft_delete()
