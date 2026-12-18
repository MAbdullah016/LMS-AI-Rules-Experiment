from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("users", "0005_user_cnic_user_gender"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="user",
            name="cnic",
        ),
        migrations.RemoveField(
            model_name="user",
            name="gender",
        ),
        migrations.RenameField(
            model_name="user",
            old_name="phone_number",
            new_name="phone",
        ),
    ]