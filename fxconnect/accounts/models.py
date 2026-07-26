from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom staff/admin user for the company management side.
    Roles control dashboard permissions (checked in views/decorators).
    """
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin'
        EDITOR = 'EDITOR', 'Editor'
        VIEWER = 'VIEWER', 'Viewer'

    role = models.CharField(
        max_length=10,
        choices=Role.choices,
        default=Role.VIEWER,
    )
    is_active_staff = models.BooleanField(
        default=True,
        help_text="Uncheck to disable a staff account without deleting it."
    )

    def is_admin(self):
        return self.role == self.Role.ADMIN

    def is_editor(self):
        return self.role in (self.Role.ADMIN, self.Role.EDITOR)

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

