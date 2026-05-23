from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import django.utils.timezone


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("interview_api", "0003_studyactivity"),
    ]

    operations = [
        migrations.CreateModel(
            name="QuestionPracticeRecord",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("question_id", models.CharField(db_index=True, max_length=160)),
                ("role", models.CharField(db_index=True, max_length=64)),
                ("role_label", models.CharField(blank=True, max_length=128)),
                ("topic", models.CharField(blank=True, db_index=True, max_length=128)),
                ("question", models.TextField()),
                ("answer", models.TextField(blank=True)),
                ("evaluation", models.JSONField(blank=True, default=dict)),
                ("score_total", models.FloatField(blank=True, db_index=True, null=True)),
                ("created_at", models.DateTimeField(db_index=True, default=django.utils.timezone.now)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                (
                    "user",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="question_practice_records",
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                "ordering": ["-updated_at", "-created_at"],
            },
        ),
    ]
