from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("applicants", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="applicant",
            name="heard_about",
            field=models.CharField(default="other", max_length=32),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="applicant",
            name="segment",
            field=models.CharField(default="other", max_length=32),
            preserve_default=False,
        ),
    ]