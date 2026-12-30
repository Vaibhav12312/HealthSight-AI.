from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import Department, Permission, Role, User


class PermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ["id", "code", "name", "module", "description"]


class RoleSerializer(serializers.ModelSerializer):
    permissions = PermissionSerializer(many=True, read_only=True)
    permission_ids = serializers.PrimaryKeyRelatedField(
        source="permissions", queryset=Permission.objects.all(), many=True, write_only=True, required=False
    )
    class Meta:
        model = Role
        fields = ["id", "code", "name", "description", "is_system_role", "permissions", "permission_ids"]


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ["id", "code", "name", "description", "location", "is_active", "created_at"]


class UserSerializer(serializers.ModelSerializer):
    role_detail = RoleSerializer(source="role", read_only=True)
    department_detail = DepartmentSerializer(source="department", read_only=True)
    permission_codes = serializers.SerializerMethodField()
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "email", "first_name", "last_name", "full_name", "phone_number",
            "license_number", "role", "role_detail", "department", "department_detail",
            "permission_codes", "is_active", "is_verified", "last_login", "created_at",
        ]
        read_only_fields = ["id", "last_login", "created_at"]

    def get_full_name(self, obj):
        return obj.get_full_name().strip() or obj.email

    def get_permission_codes(self, obj):
        if obj.is_superuser:
            return ["*"]
        return list(obj.role.permissions.values_list("code", flat=True)) if obj.role else []


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=10)
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)
    phone_number = serializers.CharField(max_length=30, required=False, allow_blank=True)
    license_number = serializers.CharField(max_length=80, required=False, allow_blank=True)
    role_code = serializers.CharField(max_length=50, required=False, default="RECEPTIONIST")
    department_id = serializers.UUIDField(required=False, allow_null=True)
    def validate_password(self, value):
        validate_password(value)
        return value


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=False, allow_blank=True)


class PasswordResetRequestSerializer(serializers.Serializer):
    email = serializers.EmailField()


class PasswordResetConfirmSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=10)
    def validate_new_password(self, value):
        validate_password(value)
        return value


class PasswordChangeSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=10)
    def validate_new_password(self, value):
        validate_password(value)
        return value


class AdminUserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=10)
    class Meta:
        model = User
        fields = ["id", "email", "password", "first_name", "last_name", "phone_number", "license_number", "role", "department", "is_active"]
    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)
