

from django.db import models


class UserRole(models.Model):
    code = models.CharField(max_length=50,unique=True)

    label = models.CharField(max_length=100)

    class Meta:
        db_table = "user_roles"
        ordering = ["code"]

    def __str__(self):
        return self.label