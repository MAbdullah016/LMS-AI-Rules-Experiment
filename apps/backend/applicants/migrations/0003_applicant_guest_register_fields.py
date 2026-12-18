from django.conf import settings
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("applicants", "0002_applicant_heard_about_segment"),
    ]

    operations = [
        migrations.AddField(
            model_name="applicant",
            name="full_name",
            field=models.CharField(default="", max_length=255),
        ),
        migrations.AddField(
            model_name="applicant",
            name="email",
            field=models.CharField(default="", max_length=254),
        ),
        migrations.AddField(
            model_name="applicant",
            name="mobile",
            field=models.CharField(default="", max_length=16),
        ),
        migrations.AddField(
            model_name="applicant",
            name="application_status",
            field=models.CharField(default="REGISTERED", max_length=32),
        ),
        migrations.AlterField(
            model_name="applicant",
            name="user",
            field=models.OneToOneField(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="applicant_profile",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]