from rest_framework.permissions import BasePermission


class RoleCodes:
    SUPER_ADMIN = "SUPER_ADMIN"
    HOSPITAL_ADMIN = "HOSPITAL_ADMIN"
    DOCTOR = "DOCTOR"
    NURSE = "NURSE"
    CLINICAL_ANALYST = "CLINICAL_ANALYST"
    RECEPTIONIST = "RECEPTIONIST"
    AUDITOR = "AUDITOR"


def get_user_role_code(user) -> str:
    if not user or not user.is_authenticated:
        return ""
    if user.is_superuser:
        return RoleCodes.SUPER_ADMIN
    if getattr(user, "role", None):
        return user.role.code
    return ""


def user_has_permission_code(user, perm_code: str) -> bool:
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    role = getattr(user, "role", None)
    if not role:
        return False
    if role.code == RoleCodes.SUPER_ADMIN:
        return True
    return role.permissions.filter(code=perm_code).exists()


class HasRolePermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        required_perm = getattr(view, "required_permission", None)
        if required_perm and not user_has_permission_code(user, required_perm):
            return False
        required_roles = getattr(view, "required_roles", None)
        if required_roles:
            return get_user_role_code(user) in required_roles
        return True


class IsSuperOrHospitalAdmin(BasePermission):
    def has_permission(self, request, view):
        return get_user_role_code(request.user) in {RoleCodes.SUPER_ADMIN, RoleCodes.HOSPITAL_ADMIN}


class IsClinicalStaff(BasePermission):
    def has_permission(self, request, view):
        return get_user_role_code(request.user) in {
            RoleCodes.SUPER_ADMIN,
            RoleCodes.HOSPITAL_ADMIN,
            RoleCodes.DOCTOR,
            RoleCodes.NURSE,
        }


class IsAuditorOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return get_user_role_code(request.user) in {
            RoleCodes.SUPER_ADMIN,
            RoleCodes.HOSPITAL_ADMIN,
            RoleCodes.AUDITOR,
        }


class IsPatientAuthorized(BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user
        role = get_user_role_code(user)
        patient = obj if hasattr(obj, "mrn") else getattr(obj, "patient", None)
        if patient is None:
            return False
        if role in {RoleCodes.SUPER_ADMIN, RoleCodes.HOSPITAL_ADMIN}:
            return True
        if role == RoleCodes.DOCTOR:
            return patient.primary_physician_id == user.id or (
                user.department_id and patient.department_id == user.department_id
            )
        if role == RoleCodes.NURSE:
            return patient.assigned_nurses.filter(id=user.id).exists() or (
                user.department_id and patient.department_id == user.department_id
            )
        if role == RoleCodes.RECEPTIONIST:
            return request.method in ("GET", "HEAD", "OPTIONS", "POST", "PUT", "PATCH")
        if role == RoleCodes.CLINICAL_ANALYST:
            return request.method in ("GET", "HEAD", "OPTIONS")
        return False
