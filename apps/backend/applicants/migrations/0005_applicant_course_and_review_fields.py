from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("courses", "0001_initial"),
        ("applicants", "0004_rename_full_name_applicant_name"),
    ]

    operations = [
        migrations.AddField(
            model_name="applicant",
            name="course",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="applicants",
                to="courses.course",
            ),
        ),
        migrations.AddField(
            model_name="applicant",
            name="rejection_reason",
            field=models.TextField(blank=True, null=True),
        ),
    ]