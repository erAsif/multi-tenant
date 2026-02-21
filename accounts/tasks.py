from celery import shared_task
from django.db.models import F
from .models import FeatureUsage,Tenant,Feature,Plan

@shared_task
def increase_all_feature_usage_monthly():
    FeatureUsage.objects.update(
        used=F("used") + 1
    )

@shared_task
def increase_feature_usage_task(tenant_id, feature_id):
    from django.db.models import F
    from .models import FeatureUsage, Tenant, Feature

    tenant = Tenant.objects.get(id=tenant_id)
    feature = Feature.objects.get(id=feature_id)

    FeatureUsage.objects.filter(
        tenant=tenant,
        feature=feature
    ).update(used=F("used") + 1)

@shared_task
def create_feature_usage_for_plan(tenant_id, plan_id):

    tenant = Tenant.objects.get(id=tenant_id)
    plan = Plan.objects.get(id=plan_id)

    for feature in plan.features.all():
        FeatureUsage.objects.get_or_create(
            tenant=tenant,
            feature=feature,
            defaults={"used": 0}
        )