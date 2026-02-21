from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin



class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):

        extra_fields.setdefault("is_superadmin", True)  
        extra_fields.setdefault("is_staff", True)       
        extra_fields.setdefault("is_superuser", True)   
        extra_fields.setdefault("is_tenant", False)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("is_superuser", True)   

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")
        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")

        return self.create_user(email, password, **extra_fields)

class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255, blank=True)

 
    is_superadmin = models.BooleanField(default=False)
    is_tenant = models.BooleanField(default=False)  
    is_staff = models.BooleanField(default=False)    
    is_active = models.BooleanField(default=True)

    tenant = models.ForeignKey(
        "Tenant", on_delete=models.CASCADE, null=True, blank=True, related_name="users"
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    def __str__(self):
        return self.email

    @property
    def is_tenant_user(self):
        return self.is_staff and not self.is_superadmin
    
    @property
    def role(self):
        if self.is_superadmin:
            return "superadmin"
        elif self.is_tenant:
            return "tenant"
        else:
            return "tenant_user"

class Tenant(models.Model):
    name = models.CharField(max_length=255)
    domain = models.CharField(max_length=255, unique=True)
    plan = models.ForeignKey("Plan", on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    
class Feature(models.Model):
    feature_name = models.CharField(max_length=50)  # F1, F2, F3
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return self.feature_name

class Plan(models.Model):
    name = models.CharField(max_length=50)  # A, B
    features = models.ManyToManyField(Feature, related_name="plans")

    def __str__(self):
        return self.name
    

class FeatureUsage(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE)
    feature = models.ForeignKey(Feature, on_delete=models.CASCADE)
    used = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("tenant", "feature")