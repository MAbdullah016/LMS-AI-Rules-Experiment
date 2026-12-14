from django.db import models


class Applicant(models.Model):
    user = models.OneToOneField(
        "users.User",
        on_delete=models.PROTECT,
        related_name="applicant_profile",
    )
    cnic = models.CharField(max_length=13, unique=True)
    province = models.CharField(max_length=32)
    gender = models.CharField(max_length=16)
    is_person_with_disability = models.CharField(max_length=10, null=True, blank=True)
    segment = models.CharField(max_length=32)
    heard_about = models.CharField(max_length=32)
    application_status = models.CharField(max_length=32, default="REGISTERED")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "applicants"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Applicant {self.id} (user={self.user_id})"