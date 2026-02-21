from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, Tenant, Plan, Feature
from django.utils.translation import gettext_lazy as _


class UserAdmin(BaseUserAdmin):
    model = User
    ordering = ["email"]
    list_display = ["email", "full_name", "is_superadmin", "is_tenant", "is_staff", "tenant"]
    
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (_("Personal info"), {"fields": ("full_name",)}),
        (_("Permissions"), {"fields": ("is_active", "is_staff", "is_superadmin", "is_tenant", "groups", "user_permissions")}),
        (_("Important dates"), {"fields": ("last_login",)}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "full_name", "password1", "password2", "is_staff", "is_superadmin", "is_tenant"),
        }),
    )

    search_fields = ("email", "full_name")
    list_filter = ("is_superadmin", "is_tenant", "is_staff")



class TenantAdmin(admin.ModelAdmin):
    list_display = ["name", "domain", "plan", "created_at"]
    search_fields = ["name", "domain"]
    list_filter = ["plan"]



class PlanAdmin(admin.ModelAdmin):
    list_display = ["name"]
    filter_horizontal = ["features"] 



class FeatureAdmin(admin.ModelAdmin):
    list_display = ["feature_name", "description"]
    search_fields = ["feature_name"]


admin.site.register(User, UserAdmin)
admin.site.register(Tenant, TenantAdmin)
admin.site.register(Plan, PlanAdmin)
admin.site.register(Feature, FeatureAdmin)