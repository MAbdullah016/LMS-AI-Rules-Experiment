"""
Django persistence model for UserRole.

NOT EXECUTED IN THIS SANDBOX — see users/models/user.py for why.

User roles are stored in a dedicated database table as requested by the
system architecture. The User model references this table through a
ForeignKey.

Roles are dynamic database entities. ADMIN, LEARNER, and INSTRUCTOR are
initial/default roles, but additional roles can be created in the future
through the UserRole CRUD flow.

The `code` value is normalized by the domain entity and stored as a unique
database value. The database uniqueness constraint prevents duplicate role
codes.

The model is intentionally separate from the domain UserRoleEntity so that
the domain layer remains framework-agnostic.
"""

from django.db import models


class UserRole(models.Model):
    code = models.CharField(max_length=50,unique=True)

    label = models.CharField(max_length=100)

    class Meta:
        db_table = "user_roles"
        ordering = ["code"]

    def __str__(self):
        return self.label