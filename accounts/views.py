from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from .models import User, Tenant, Plan, Feature
from .serializers import UserSerializer, TenantSerializer, PlanSerializer, PlanCreateSerializer, FeatureSerializer, LoginSerializer,FeatureUsage,FeatureUsageIncreaseSerializer
from accounts.premissions import IsSuperAdmin, IsTenantAdmin
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from drf_spectacular.utils import extend_schema
from django.utils.crypto import get_random_string
from django.db.models import F
from django.shortcuts import get_object_or_404
from .tasks import create_feature_usage_for_plan


@extend_schema(
    request=LoginSerializer,
    responses={200: dict},
    description="Login API for superadmin and tenant users"
)
class LoginView(APIView):
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]

        # Create JWT token
        refresh = RefreshToken.for_user(user)
        return Response({
            "role": user.role,
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        }, status=status.HTTP_200_OK)

# Superadmin 

class SuperadminTenantViewSet(viewsets.ModelViewSet):
    queryset = Tenant.objects.all()
    serializer_class = TenantSerializer
    permission_classes = [IsAuthenticated, IsSuperAdmin]

    def perform_create(self, serializer):
        tenant = serializer.save()
        default_password = get_random_string(length=8)

        tenant_user = User.objects.create_user(
            email=f"{tenant.name}@{tenant.domain}.com", 
            password=default_password,
            is_tenant=True,
            is_staff=True,  
            tenant=tenant
        )

        self.extra_response = {
            "tenant_user_email": tenant_user.email,
            "tenant_user_password": default_password
        }

class SuperadminUserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.filter(is_tenant=True) 
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsSuperAdmin]

class SuperadminPlanViewSet(viewsets.ModelViewSet):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer
    permission_classes = [IsAuthenticated, IsSuperAdmin]

    def get_serializer_class(self):
        if self.action in ["create", "update"]:
            return PlanCreateSerializer
        return PlanSerializer

class SuperadminFeatureViewSet(viewsets.ModelViewSet):
    queryset = Feature.objects.all()
    serializer_class = FeatureSerializer
    permission_classes = [IsAuthenticated, IsSuperAdmin]

# Tenant Views
class TenantUserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsTenantAdmin]

    def get_queryset(self):
        return User.objects.filter(
            is_staff=True, 
            tenant=self.request.user.tenant
        )

    def perform_create(self, serializer):
        serializer.save(
            is_staff=True,
            is_tenant=False, 
            tenant=self.request.user.tenant 
        )

class TenantPlanSelectViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=["post"])
    def select_plan(self, request, pk=None):

        tenant = request.user.tenant
        plan = get_object_or_404(Plan, pk=pk)

        tenant.plan = plan
        tenant.save()

        # celery call
        create_feature_usage_for_plan.delay(
            tenant.id,
            plan.id
        )

        return Response({
            "detail": f"Plan {plan.name} selected for tenant {tenant.name}"
        })
class IncreaseFeatureUsageAPIView(APIView):
    permission_classes = [IsAuthenticated, IsTenantAdmin]

    def post(self, request):

        serializer = FeatureUsageIncreaseSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        feature_code = serializer.validated_data["feature_code"]
        tenant = request.user.tenant

        feature = Feature.objects.get(code=feature_code)

        usage, created = FeatureUsage.objects.get_or_create(
            tenant=tenant,
            feature=feature,
            defaults={"used": 0}
        )

        FeatureUsage.objects.filter(
            tenant=tenant,
            feature=feature
        ).update(
            used=F("used") + 1
        )

        return Response({"detail": "usage increased"})