from django.db import models


class EventSettings(models.Model):
    """행사당 1행(pk=1). 관리자에서 이벤트 순번·다음 승선 순번을 조정."""

    id = models.PositiveSmallIntegerField(primary_key=True, default=1, editable=False)
    milestone_rank = models.PositiveIntegerField(
        default=500,
        verbose_name="이벤트(축하) 승선 순번",
        help_text="승선 순번이 이 값과 같으면 기념 축하 화면으로 안내합니다.",
    )
    manual_next_rank = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="다음 승선 순번(수동, 1회)",
        help_text="비우면 자동(현재 최고 순번+1). 숫자를 넣으면 다음 등록 1건에만 적용 후 자동으로 비워집니다. 현재 최고 순번보다 커야 합니다.",
    )

    class Meta:
        verbose_name = "행사·승선 설정"
        verbose_name_plural = "행사·승선 설정"

    def __str__(self):
        return "행사·승선 설정"


class VisitLog(models.Model):
    # 1. 입장 시 받는 정보
    name = models.CharField(max_length=50, verbose_name="이름")
    phone = models.CharField(max_length=20, verbose_name="연락처")
    affiliation = models.CharField(
        max_length=30, verbose_name="소속", blank=True, default=""
    )
    entered_at = models.DateTimeField(auto_now_add=True, verbose_name="입장시간")

    # 2. 퇴장(리뷰) 시 업데이트되는 정보
    review_content = models.TextField(blank=True, null=True, verbose_name="리뷰내용")
    rank = models.IntegerField(
        blank=True, null=True, verbose_name="승선순번"
    )
    is_winner = models.BooleanField(
        default=False, verbose_name="기념 승선자(예: 500번째)"
    )
    reviewed_at = models.DateTimeField(blank=True, null=True, verbose_name="리뷰작성시간")

    def __str__(self):
        return f"{self.name} ({self.phone}) - {self.rank if self.rank else '입장중'}"