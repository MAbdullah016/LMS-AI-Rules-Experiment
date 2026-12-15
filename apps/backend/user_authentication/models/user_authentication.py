from django.db import models
from users.models.user import User


class UserAuthentication(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="authentication_tokens",
    )
    token_hash = models.CharField(max_length=64, unique=True)
    token_purpose = models.CharField(max_length=20)
    expires_at = models.DateTimeField()
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    # JWT Blacklist fields
    jti = models.CharField(max_length=255, null=True, blank=True, unique=True)
    is_blacklisted = models.BooleanField(default=False)

    class Meta:
        db_table = "user_authentication"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.token_purpose} token for User {self.user_id}"