from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("event", "0002_visitlog_affiliation"),
    ]

    operations = [
        migrations.AlterField(
            model_name="visitlog",
            name="affiliation",
            field=models.CharField(
                blank=True,
                default="",
                max_length=30,
                verbose_name="소속",
            ),
        ),
        migrations.AlterField(
            model_name="visitlog",
            name="rank",
            field=models.IntegerField(
                blank=True,
                null=True,
                verbose_name="승선순번",
            ),
        ),
        migrations.AlterField(
            model_name="visitlog",
            name="is_winner",
            field=models.BooleanField(
                default=False,
                verbose_name="기념 승선자(예: 500번째)",
            ),
        ),
    ]
