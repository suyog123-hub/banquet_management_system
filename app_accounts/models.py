from django.db import models
from django.contrib.auth.models import AbstractUser
from config.basemodel import Base
from app_core.models import WeddingPalace
from django.contrib.auth.base_user import BaseUserManager

class UserManager(BaseUserManager):
    def _create_user(self, username, email, password, **extra_fields):
        """
        Create and return a user with the given credentials.
        """
        if not username:
            raise ValueError("The username must be set")
        if not email:
            raise ValueError("The email must be set")
        email = self.normalize_email(email)
        username = self.model.normalize_username(username)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_user(self, username, email=None, password=None, **extra_fields):
        """
        Create and return a normal user with role 'user'.
        """
        extra_fields.setdefault("is_staff", False)
        extra_fields.setdefault("is_superuser", False)
        extra_fields.setdefault("role", "user")
        return self._create_user(username, email, password, **extra_fields)

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        """
        Create and return a superuser with role 'superadmin'.
        """
        extra_fields.setdefault("role", "superadmin")
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self._create_user(username, email, password, **extra_fields)

    def create_admin(self, creator, username, email=None, password=None, **extra_fields):
        """
        Create and return an admin user.
        Only superusers can create admins.
        """
        if not creator.is_superuser:
            raise ValueError("Only superusers can create admins")

        extra_fields.setdefault("role", "admin")
        extra_fields.setdefault("created_by", creator)
        extra_fields.setdefault("is_staff", True)
        # Admins are staff users, not superusers. Only create_superuser may grant
        # is_superuser, otherwise an admin could create further admins/staff.
        extra_fields.setdefault("is_superuser", False)

        return self._create_user(username, email, password, **extra_fields)

    def create_staff(self, creator, username, email=None, password=None, **extra_fields):
        """
        Create and return a staff user.
        Only superusers can create staff.
        """
        if not creator.is_superuser:
            raise ValueError("Only superusers can create staff")

        extra_fields.setdefault("role", "staff")
        extra_fields.setdefault("created_by", creator)
        extra_fields.setdefault("is_staff", True)

        return self._create_user(username, email, password, **extra_fields)


class User(AbstractUser, Base):
    email = models.EmailField(unique=True)   
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    profile_picture = models.ImageField(upload_to="profiles/", blank=True, null=True)
    organization = models.ForeignKey(
        WeddingPalace,
        on_delete=models.CASCADE,
        related_name="staff",
        null=True,
        blank=True
    )
    role = models.CharField(max_length=20, choices=[
        ("superadmin", "Super Admin"),
        ("admin", "Admin"),
        ("staff", "Staff"),
        ("user", "User"),
    ], default="user")
    # this tells django to use our own custom manager
    objects = UserManager()

    def __str__(self):
        return self.username
    
