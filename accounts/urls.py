from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SuperadminTenantViewSet, SuperadminUserViewSet,
    SuperadminPlanViewSet, SuperadminFeatureViewSet,
    TenantUserViewSet, TenantPlanSelectViewSet,LoginView
)
router = DefaultRouter()

# Superadmin
router.register("tenants", SuperadminTenantViewSet,basename="tenants")
router.register("tenant-users", SuperadminUserViewSet,basename='tenant-users')
router.register("plans", SuperadminPlanViewSet,basename="plans")
router.register("features", SuperadminFeatureViewSet,basename="features")

# Tenant
router.register("users", TenantUserViewSet, basename="users")
router.register("select-plan", TenantPlanSelectViewSet, basename="plan")

urlpatterns = [
    path("", include(router.urls)),
    # login superuser and tenant for token
    path("login/", LoginView.as_view(), name="login"),

]