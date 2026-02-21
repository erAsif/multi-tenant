from rest_framework import serializers
from .models import User, Tenant, Plan, Feature, FeatureUsage
from django.contrib.auth import authenticate


class LoginSerializer(serializers.ModelSerializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["email", "password"]

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")

        if email and password:
            user = authenticate(email=email, password=password)
            if not user:
                raise serializers.ValidationError("Invalid credentials")
        else:
            raise serializers.ValidationError("Email and password required")

        data["user"] = user
        return data


class UserSerializer(serializers.ModelSerializer):
    tenant = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "is_superadmin", "is_tenant", "is_staff", "tenant", "role"]
        read_only_fields = ["is_superadmin", "is_tenant", "is_staff", "tenant", "role"]

class TenantSerializer(serializers.ModelSerializer):
    tenant_user_email = serializers.SerializerMethodField()
    tenant_user_password = serializers.SerializerMethodField()

    class Meta:
        model = Tenant
        fields = ["id", "name", "domain", "plan", "tenant_user_email", "tenant_user_password"]

    def get_tenant_user_email(self, obj):
        return getattr(self.context.get('view'), 'extra_response', {}).get("tenant_user_email")

    def get_tenant_user_password(self, obj):
        return getattr(self.context.get('view'), 'extra_response', {}).get("tenant_user_password")

class FeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feature
        fields = ["id", "feature_name", "description","price"]

    
class PlanSerializer(serializers.ModelSerializer):
    features = FeatureSerializer(many=True)
    total_price = serializers.SerializerMethodField()
    class Meta:
        model = Plan
        fields = ["id", "name", "features","total_price"]

    def get_total_price(self, obj):
        return sum(feature.price for feature in obj.features.all())

    
class PlanCreateSerializer(serializers.ModelSerializer):
    features = serializers.PrimaryKeyRelatedField(queryset=Feature.objects.all(), many=True)

    class Meta:
        model = Plan
        fields = ["id", "name", "features"]

class FeatureUsageIncreaseSerializer(serializers.ModelSerializer):
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = FeatureUsage
        fields = ["id", "tenant", "feature", "used", "total_price"]

    def get_total_price(self, obj):

        plan_feature = obj.tenant.plan.features.filter(
            id=obj.feature.id
        ).first()

        if not plan_feature:
            return 0
        return plan_feature.price * obj.used