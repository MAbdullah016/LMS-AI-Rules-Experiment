import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("users", "0006_remove_cnic_gender_rename_phone"),
    ]

    operations = [
        migrations.CreateModel(
            name="Applicant",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("cnic", models.CharField(max_length=13, unique=True)),
                ("province", models.CharField(max_length=32)),
                ("gender", models.CharField(max_length=16)),
                ("is_person_with_disability", models.BooleanField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "user",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.PROTECT,
                        related_name="applicant_profile",
                        to="users.user",
                    ),
                ),
            ],
            options={
                "db_table": "applicants",
                "ordering": ["-created_at"],
            },
        ),
    ]