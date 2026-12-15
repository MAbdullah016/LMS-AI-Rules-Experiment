"""NOT EXECUTED IN THIS SANDBOX — see users/models/user.py for why. Run
`python manage.py migrate` on a machine with Django installed to apply
this for real; verify with `python manage.py makemigrations --check`
first in case field definitions drifted from what's hand-written here."""
from django.db import migrations, models


def seed_roles(apps, schema_editor):
    """The three fixed roles this platform actually has — see
    user_role/domain/entities/user_role.py's UserRole enum, which this
    must stay in sync with. No SUPERUSER row here: that's Django's own
    is_superuser flag on the User model (see users/models/user.py),
    deliberately not duplicated as an application role — see the
    DjangoUserRoleRepository docstring for why."""
    UserRole = apps.get_model("user_role", "UserRole")
    UserRole.objects.bulk_create(
        [
            UserRole(code="ADMIN", label="Administrator"),
            UserRole(code="INSTRUCTOR", label="Instructor"),
            UserRole(code="LEARNER", label="Learner"),
            UserRole(code="APPLICANT", label="Applicant"),
        ]
    )


def unseed_roles(apps, schema_editor):
    UserRole = apps.get_model("user_role", "UserRole")
    UserRole.objects.filter(code__in=["ADMIN", "INSTRUCTOR", "LEARNER", "APPLICANT"]).delete()


class Migration(migrations.Migration):
    initial = True
    dependencies = []

    operations = [
        migrations.CreateModel(
            name="UserRole",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("code", models.CharField(max_length=20, unique=True)),
                ("label", models.CharField(max_length=100)),
            ],
            options={
                "db_table": "user_roles",
                "ordering": ["code"],
            },
        ),
        migrations.RunPython(seed_roles, reverse_code=unseed_roles),
    ]
