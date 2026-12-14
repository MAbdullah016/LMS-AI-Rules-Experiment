"""NOT EXECUTED IN THIS SANDBOX — see users/models/user.py for why. This
was hand-written to mirror what `python manage.py makemigrations` would
produce. Given real Django has now surfaced two mistakes in this exact
file (missing the auth dependency below, and the wrong manager class —
see users/models/user.py's changelog note if one exists, or just the
git history), treat this file as a rough draft: the recommended path is
to delete this and user_role's 0001_initial.py, drop the dev database,
and let `makemigrations` generate both from scratch against the real
models. That sidesteps every remaining hand-authoring mistake I can't
catch without a real Django install to verify against — safe to do now
since nothing has real data in it yet."""
import django.db.models.deletion
from django.db import migrations, models

import users.models.user


class Migration(migrations.Migration):
    initial = True

    dependencies = [
        ("user_role", "0001_initial"),
        # Required because of the groups/user_permissions M2M fields
        # below (from PermissionsMixin) — without this, Django has no
        # reason to apply auth's migrations before this one, and
        # creating the M2M "through" table fails with "Related model
        # 'auth.group' cannot be resolved". 0012 has been auth's last
        # schema migration for a long time; if your installed Django
        # version has a later one, let makemigrations correct this
        # instead of trusting the hardcoded name.
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.CreateModel(
            name="User",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("password", models.CharField(max_length=128, verbose_name="password")),
                ("last_login", models.DateTimeField(blank=True, null=True, verbose_name="last login")),
                ("is_superuser", models.BooleanField(
                    default=False,
                    help_text="Designates that this user has all permissions without explicitly assigning them.",
                    verbose_name="superuser status",
                )),
                ("name", models.CharField(max_length=255)),
                ("email", models.EmailField(max_length=254, unique=True)),
                ("is_active", models.BooleanField(default=True)),
                ("is_staff", models.BooleanField(default=False)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("role", models.ForeignKey(
                    on_delete=django.db.models.deletion.PROTECT,
                    related_name="users",
                    to="user_role.userrole",
                )),
                ("groups", models.ManyToManyField(
                    blank=True,
                    related_name="user_set",
                    related_query_name="user",
                    to="auth.group",
                    verbose_name="groups",
                )),
                ("user_permissions", models.ManyToManyField(
                    blank=True,
                    related_name="user_set",
                    related_query_name="user",
                    to="auth.permission",
                    verbose_name="user permissions",
                )),
            ],
            options={
                "db_table": "users",
                "ordering": ["-created_at"],
            },
            managers=[
                # Must be the actual custom manager, not a generic
                # BaseUserManager — this exact mismatch is what made
                # `makemigrations` generate 0002_alter_user_managers...
                # against the hand-written version of this file.
                ("objects", users.models.user.UserManager()),
            ],
        ),
    ]
