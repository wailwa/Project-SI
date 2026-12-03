from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import BaseUserManager
from django.conf import settings
from django.utils import timezone

class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email required")

        email = self.normalize_email(email.strip())
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        if not password:
            raise ValueError("A password is required for a superuser")
        if extra_fields.get("is_staff", True) is not True:
            raise ValueError("Superusers must have is_staff=True")
        if extra_fields.get("is_superuser", True) is not True:
            raise ValueError("Superusers must have is_superuser=True")
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    class Role(models.TextChoices): #Choices to choose user role when creating a user
        MANAGER = "MANAGER"
        ACCOMMODATION_OFFICER = "ACCOMMODATION_OFFICER"
        FINANCE_OFFICER = "FINANCE_OFFICER"
        RECEPTION = "RECEPTION"
        MAINTENANCE = "MAINTENANCE"
        STUDENT = "STUDENT"

    username = None
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=50, blank=True)
    role = models.CharField(max_length=50, choices=Role.choices)
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["first_name", "last_name", "role"]
    objects = UserManager()

    def __str__(self):
        return self.get_full_name() or self.email



class Notification(models.Model):

    class Type(models.TextChoices):
        INFO = "INFO", "Information"
        SUCCESS = "SUCCESS", "Success"
        WARNING = "WARNING", "Warning"
        ACTION_REQUIRED = "ACTION_REQUIRED", "Action Required"

    notification_type = models.CharField(max_length=20, choices=Type.choices, default=Type.INFO)

    link = models.CharField(max_length=255, blank=True)
    title = models.CharField(max_length=50)
    message = models.TextField()

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )

    class Meta:
        ordering = ("-created_at",)

    def mark_read(self):
        if not self.is_read:
            self.is_read = True
            self.read_at = timezone.now()
            self.save(update_fields=["is_read", "read_at"])

class AuditLog(models.Model):

    class Action(models.TextChoices):
        CREATE = "CREATE", "Create"
        UPDATE = "UPDATE", "Update"
        DELETE = "DELETE", "Delete"
        LOGIN = "LOGIN", "Login"
        LOGOUT = "LOGOUT", "Logout"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="audit_logs"
    )

    model_name = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)

    action = models.CharField(max_length=50, choices=Action.choices
    )

    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.JSONField(default=dict, blank=True)

    status = models.BooleanField(default=True)

    @classmethod
    def create_log(cls, user, action, obj, details=None):
        return cls.objects.create(
            user=user,
            action=action,
            model_name=obj._meta.label,
            object_id=str(obj.pk),
            details=details or {}
        )

    
class Favourite(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="favourites"
    )

    label = models.CharField(max_length=50)
    url = models.CharField(max_length=255)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=("user", "url"), name="unique_favourite_url_per_user")
        ]
        ordering = ("label",)

    def __str__(self):
        return self.label
