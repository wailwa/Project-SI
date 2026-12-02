from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import BaseUserManager
from django.conf import settings

class UserManager(BaseUserManager):

    def create_user(self, email, password=None, **extra):
        if not email:
            raise ValueError("Email required")

        email = self.normalize_email(email)
        user = self.model(email=email, **extra)
        user.set_password(password) #Password is hashed
        user.save(using=self._db)

        return user

    def create_superuser(self, email, password= None, **extra):

        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("is_active", True)

        return self.create_user(email, password, **extra)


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
    role = models.CharField(max_length=50, choices=Role.choices) #the chosen role from Role class
    USERNAME_FIELD = "email" #email is mandatory
    REQUIRED_FIELDS = ["first_name", "last_name"] #full name is mandatory
    objects = UserManager() #Object contains the user creating method. ex: User.objects.create_user(email= "Ouail@gmail.com", password= "qsd", role= User.Role.STUDENT), can also create admin user using User.objects.cretae_superuser(same_fields)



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
