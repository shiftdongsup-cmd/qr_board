from django.db import migrations, models


def seed_event_settings(apps, schema_editor):
    EventSettings = apps.get_model("event", "EventSettings")
    EventSettings.objects.get_or_create(
        pk=1,
        defaults={"milestone_rank": 500, "manual_next_rank": None},
    )


class Migration(migrations.Migration):

    dependencies = [
        ("event", "0003_alter_visitlog_labels_and_affiliation"),
    ]

    operations = [
        migrations.CreateModel(
            name="EventSettings",
            fields=[
                (
                    "id",
                    models.PositiveSmallIntegerField(
                        default=1,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                (
                    "milestone_rank",
                    models.PositiveIntegerField(
                        default=500,
                        help_text="승선 순번이 이 값과 같으면 기념 축하 화면으로 안내합니다.",
                        verbose_name="이벤트(축하) 승선 순번",
                    ),
                ),
                (
                    "manual_next_rank",
                    models.PositiveIntegerField(
                        blank=True,
                        help_text="비우면 자동(현재 최고 순번+1). 숫자를 넣으면 다음 등록 1건에만 적용 후 자동으로 비워집니다. 현재 최고 순번보다 커야 합니다.",
                        null=True,
                        verbose_name="다음 승선 순번(수동, 1회)",
                    ),
                ),
            ],
            options={
                "verbose_name": "행사·승선 설정",
                "verbose_name_plural": "행사·승선 설정",
            },
        ),
        migrations.RunPython(seed_event_settings, migrations.RunPython.noop),
    ]
