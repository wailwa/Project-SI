from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import BaseUserManager
from django.contrib.auth.models import User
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

        return self.create_user(email, password, extra)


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
    role = models.CharField(max_length=50, choices=Role) #the chosen role from Role class
    USERNAME_FIELD = "email" #email is mandatory
    REQUIRED_FIELDS = ["first_name", "last_name"] #full name is mandatory
    objects = UserManager() #Object contains the user creating method. ex: User.objects.create_user(email= "Ouail@gmail.com", password= "qsd", role= User.Role.STUDENT), can also create admin user using User.objects.cretae_superuser(same_fields)



class Notification:
    class Type(models.TextChoices):
        INFO = "INFO", "Information"
        SUCCESS = "SUCCESS", "Success"
        WARNING = "WARNING", "Warning"
        ACTION_REQUIRED = "ACTION_REQUIRED", "Action Required"

    type= notification_type = models.CharField(max_length=20, choices=Type.choices, default=Type.INFO)
    link = models.CharField(max_length=255, blank=True)
    title = models.CharField(max_lenght=50, blank=False)
    message = models.TextField()
    isRead= models.BooleanField(default= False)
    createdAt= models.DateField(auto_now_add= True)
    readAt= models.DateField(null=True, blank=True)

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

class AuditLog:

    class Action(models.TextChoices):
        CREATE = "CREATE", "Create"
        UPDATE = "UPDATE", "Update"
        DELETE = "DELETE", "Delete"
        LOGIN = "LOGIN", "Login"
        LOGOUT = "LOGOUT", "Logout"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    modified_model_name = models.CharField(max_length=30, blank=False)
    object_id = models.CharField(max_length= 30, blank=False)
    action = models.CharField(max_length=50, choices=Action.choices)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.JSONField()
    status = models.BooleanField(default=True)

    @classmethod
    def create_log(cls, user, action, obj, details=None):

        return cls.objects.create(
            user=user,
            action=action,
            model_name=obj.__meta.label,
            object_id=str(obj.pk),
            details=details or {}
        )

class Favourite:

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    label= models.CharField(max_length=50)
    url= models.CharField(max_length=50)
