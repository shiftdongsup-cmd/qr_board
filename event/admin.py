from django.contrib import admin
from django.db.models import Max
from import_export.admin import ImportExportModelAdmin

from .models import EventSettings, VisitLog
from django.contrib import messages


@admin.register(EventSettings)
class EventSettingsAdmin(admin.ModelAdmin):
    list_display = (
        "milestone_rank",
        "manual_next_rank",
        "display_max_rank",
        "display_next_auto",
    )
    readonly_fields = (
        "display_max_rank",
        "display_ranked_count",
        "display_next_auto",
    )

    fieldsets = (
        (
            "설정",
            {
                "fields": ("milestone_rank", "manual_next_rank"),
            },
        ),
        (
            "현황(읽기 전용)",
            {
                "fields": ("display_max_rank", "display_ranked_count", "display_next_auto"),
                "description": "다음 자동 순번은 '수동 다음 순번'이 비어 있을 때 적용됩니다.",
            },
        ),
    )

    @admin.display(description="현재 최고 승선 순번")
    def display_max_rank(self, obj):
        m = VisitLog.objects.filter(rank__isnull=False).aggregate(v=Max("rank"))["v"]
        return m if m is not None else "—"

    @admin.display(description="승선 순번 부여 완료 건수")
    def display_ranked_count(self, obj):
        return VisitLog.objects.filter(rank__isnull=False).count()

    @admin.display(description="다음 자동 순번(예상)")
    def display_next_auto(self, obj):
        m = VisitLog.objects.filter(rank__isnull=False).aggregate(v=Max("rank"))["v"]
        return (m or 0) + 1

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(VisitLog)
# [수정 2] 상속받는 클래스를 변경합니다. (이 안에 ModelAdmin 기능이 다 들어있습니다)
class VisitLogAdmin(ImportExportModelAdmin):
    list_display = (
        "name",
        "phone",
        "affiliation",
        "rank",
        "is_winner",
        "entered_at",
        "reviewed_at",
    )
    search_fields = ('name', 'phone')
    list_filter = ('is_winner', 'rank', 'entered_at')

    # 액션 메뉴 등록 (기존 커스텀 삭제 기능 유지)
    actions = ['delete_selected_custom']

    @admin.action(description='선택한 기록 삭제')
    def delete_selected_custom(self, request, queryset):
        selected_count = queryset.count()
        queryset.delete()
        
        self.message_user(
            request, 
            f"선택한 {selected_count}건의 기록을 삭제했습니다.", 
            messages.SUCCESS
        )