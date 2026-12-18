from django.db import models


class Applicant(models.Model):
    user = models.OneToOneField(
        "users.User",
        on_delete=models.PROTECT,
        related_name="applicant_profile",
        null=True,
        blank=True,
    )
    name = models.CharField(max_length=255, default="")
    email = models.CharField(max_length=254, default="")
    mobile = models.CharField(max_length=16, default="")
    cnic = models.CharField(max_length=13, unique=True)
    province = models.CharField(max_length=32)
    gender = models.CharField(max_length=16)
    is_person_with_disability = models.BooleanField()
    segment = models.CharField(max_length=32)
    heard_about = models.CharField(max_length=32)
    application_status = models.CharField(max_length=32, default="REGISTERED")
    course = models.ForeignKey(
        "courses.Course",
        on_delete=models.PROTECT,
        related_name="applicants",
        null=True,
        blank=True,
    )
    rejection_reason = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "applicants"
        ordering = ["-created_at"]

    def __str__(self):
        user_label = self.user_id if self.user_id else "guest"
        return f"Applicant {self.id} (user={user_label})"