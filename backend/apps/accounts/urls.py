from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    CustomTokenRefreshView, DepartmentViewSet, LoginView, LogoutView, MeView,
    PasswordChangeView, PasswordResetConfirmView, PasswordResetRequestView,
    PermissionListView, RegisterView, RoleViewSet, UserAdminViewSet,
)

router = DefaultRouter()
router.register("users", UserAdminViewSet, basename="admin-users")
router.register("roles", RoleViewSet, basename="admin-roles")
router.register("departments", DepartmentViewSet, basename="departments")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("refresh/", CustomTokenRefreshView.as_view(), name="auth-refresh"),
    path("me/", MeView.as_view(), name="auth-me"),
    path("password-reset/", PasswordResetRequestView.as_view(), name="auth-password-reset"),
    path("password-reset/confirm/", PasswordResetConfirmView.as_view(), name="auth-password-reset-confirm"),
    path("password-change/", PasswordChangeView.as_view(), name="auth-password-change"),
    path("permissions/", PermissionListView.as_view(), name="admin-permissions"),
    path("", include(router.urls)),
]
