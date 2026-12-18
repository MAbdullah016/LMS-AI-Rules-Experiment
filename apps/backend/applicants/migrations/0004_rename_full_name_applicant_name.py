from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("applicants", "0003_applicant_guest_register_fields"),
    ]

    operations = [
        migrations.RenameField(
            model_name="applicant",
            old_name="full_name",
            new_name="name",
        ),
    ]