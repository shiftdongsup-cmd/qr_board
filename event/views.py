from django.contrib import messages
from django.db import transaction
from django.db.models import Max
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie

from .identifiers import normalize_name, normalize_phone
from .models import EventSettings, VisitLog
from .utils import update_sheet


def _visit_for_phone_and_name(phone_norm: str, name_norm: str):
    """동일 전화번호 행 중, 정규화한 이름이 일치하는 VisitLog 1건."""
    for log in VisitLog.objects.filter(phone=phone_norm):
        if normalize_name(log.name) == name_norm:
            return log
    return None


def input_view(request):
    if request.method == "POST":
        user_text = request.POST.get("user_input")
        data_to_save = [user_text, "작업완료"]
        update_sheet(data_to_save)
        return render(request, "success.html")
    return render(request, "input.html")


def home_redirect(request):
    """루트(구 QR): 승선명부 흐름으로 안내."""
    return redirect("boarding_form")


@ensure_csrf_cookie
def boarding_form(request):
    """QR A — 승선명부: 이름·전화·소속 입력 (이름 중심 UX)."""
    return render(request, "boarding_entry.html")


def boarding_submit(request):
    """승선명부 전송 → 순번 부여 → 결과 화면(세션 1회용)."""
    if request.method != "POST":
        return redirect("boarding_form")

    name_raw = request.POST.get("name", "")
    phone_raw = request.POST.get("phone", "")
    affiliation = (request.POST.get("affiliation") or "").strip()[:30]

    name = normalize_name(name_raw)
    phone = normalize_phone(phone_raw)

    if not name:
        messages.error(request, "이름을 입력해 주세요.")
        return render(request, "boarding_entry.html")
    if not phone:
        messages.error(request, "전화번호를 입력해 주세요. (숫자만 입력해도 됩니다)")
        return render(request, "boarding_entry.html")
    if len(phone) < 10 or len(phone) > 15:
        messages.error(
            request,
            "전화번호 형식이 올바르지 않습니다. 승선 등록 시 입력한 번호를 확인해 주세요.",
        )
        return render(request, "boarding_entry.html")

    with transaction.atomic():
        existing = _visit_for_phone_and_name(phone, name)
        if existing and existing.rank is not None:
            messages.error(
                request,
                "이미 승선명부 등록이 완료된 이름·전화번호입니다. "
                "퇴장 안내에 따라 전하고 싶은 내용 QR을 이용해 주세요.",
            )
            return render(request, "boarding_entry.html")

        cfg, _ = EventSettings.objects.select_for_update().get_or_create(
            pk=1,
            defaults={"milestone_rank": 500, "manual_next_rank": None},
        )

        mx = (
            VisitLog.objects.select_for_update()
            .filter(rank__isnull=False)
            .aggregate(m=Max("rank"))
        )["m"]
        if cfg.manual_next_rank is not None and cfg.manual_next_rank > (mx or 0):
            my_rank = cfg.manual_next_rank
        else:
            my_rank = (mx or 0) + 1

        if cfg.manual_next_rank is not None:
            cfg.manual_next_rank = None
            cfg.save(update_fields=["manual_next_rank"])

        is_milestone = my_rank == cfg.milestone_rank

        if existing and existing.rank is None:
            log = existing
            log.name = name
            log.affiliation = affiliation
            log.rank = my_rank
            log.is_winner = is_milestone
            log.save(
                update_fields=["name", "affiliation", "rank", "is_winner"]
            )
        else:
            log = VisitLog.objects.create(
                name=name,
                phone=phone,
                affiliation=affiliation,
                rank=my_rank,
                is_winner=is_milestone,
            )

    request.session["boarding_result_log_id"] = log.id
    request.session["boarding_phone"] = phone
    request.session["boarding_name"] = name
    # 전하고 싶은 내용은 같은 브라우저 세션의 VisitLog와만 연결(화면에 이름·전화 입력 없음)
    request.session["exit_survey_log_id"] = log.id
    return redirect("boarding_result")


def boarding_result(request):
    """등록 직후에만 표시 (세션에 저장된 log_id 1회 소비)."""
    log_id = request.session.pop("boarding_result_log_id", None)
    phone = request.session.pop("boarding_phone", None)
    name = request.session.pop("boarding_name", None)
    if not log_id or not phone or not name:
        messages.warning(
            request,
            "결과 화면은 승선 등록 직후에만 표시됩니다. "
            "승선명부 QR을 다시 스캔해 등록을 진행해 주세요.",
        )
        return redirect("boarding_form")

    log = get_object_or_404(VisitLog, pk=log_id)
    if log.phone != phone or normalize_name(log.name) != normalize_name(name):
        messages.error(
            request,
            "결과 화면을 표시할 수 없습니다. 승선명부 등록을 다시 진행해 주세요.",
        )
        return redirect("boarding_form")

    cfg, _ = EventSettings.objects.get_or_create(
        pk=1,
        defaults={"milestone_rank": 500, "manual_next_rank": None},
    )
    ctx = {"log": log, "name": log.name, "milestone_rank": cfg.milestone_rank}
    if log.rank == cfg.milestone_rank:
        return render(request, "boarding_result_milestone.html", ctx)
    return render(request, "boarding_result_normal.html", ctx)


@ensure_csrf_cookie
def exit_survey_form(request):
    """전하고 싶은 내용: 세션에 묶인 승선 VisitLog에만 저장. 화면에 이름·전화 입력 없음."""
    log_id = request.session.get("exit_survey_log_id")
    if not log_id:
        return render(
            request,
            "exit_survey.html",
            {
                "survey_allowed": False,
                "error_message": (
                    "이 기기에서는 아직 승선명부와 연결되지 않았습니다. "
                    "**먼저 이 휴대폰(또는 이 브라우저)에서 승선명부**를 완료한 뒤, "
                    "이 페이지를 다시 열어 주세요."
                ),
                "error_hint": (
                    "승선은 A폰, 전하고 싶은 내용은 B폰에서 하면 서로 다른 브라우저라 자동 연결이 되지 않습니다. "
                    "그때는 **승선을 등록한 같은 기기**로 전하고 싶은 내용 페이지를 열거나, 현장 안내를 따라 주세요."
                ),
            },
        )

    log = VisitLog.objects.filter(pk=log_id).first()
    if not log:
        request.session.pop("exit_survey_log_id", None)
        return render(
            request,
            "exit_survey.html",
            {
                "survey_allowed": False,
                "error_message": "연결된 승선 기록을 찾을 수 없습니다. 승선명부부터 다시 진행해 주세요.",
            },
        )

    if log.rank is None:
        return render(
            request,
            "exit_survey.html",
            {
                "survey_allowed": False,
                "error_message": (
                    "승선 순번이 없는 기록입니다. **승선명부**를 먼저 완료해 주세요."
                ),
            },
        )

    if log.review_content:
        return render(
            request,
            "exit_survey.html",
            {
                "survey_allowed": False,
                "error_message": (
                    "이미 전하고 싶은 내용을 제출하셨습니다. "
                    "수정이 필요하면 현장 스태프에게 문의해 주세요."
                ),
            },
        )

    return render(request, "exit_survey.html", {"survey_allowed": True})


def exit_submit(request):
    if request.method != "POST":
        return redirect("exit_form")

    log_id = request.session.get("exit_survey_log_id")
    if not log_id:
        return render(
            request,
            "exit_survey.html",
            {
                "survey_allowed": False,
                "error_message": (
                    "세션이 만료되었거나 승선 연결이 없습니다. "
                    "승선명부를 이 기기에서 다시 완료한 뒤 제출해 주세요."
                ),
            },
        )

    log = VisitLog.objects.filter(pk=log_id).first()
    if not log:
        request.session.pop("exit_survey_log_id", None)
        return render(
            request,
            "exit_survey.html",
            {
                "survey_allowed": False,
                "error_message": "연결된 승선 기록을 찾을 수 없습니다.",
            },
        )

    if log.rank is None:
        return render(
            request,
            "exit_survey.html",
            {
                "survey_allowed": False,
                "error_message": "승선 순번이 없는 기록입니다. 승선명부부터 진행해 주세요.",
            },
        )
    if log.review_content:
        return render(
            request,
            "exit_survey.html",
            {
                "survey_allowed": False,
                "error_message": (
                    "이미 전하고 싶은 내용을 제출하셨습니다. "
                    "수정이 필요하면 현장 스태프에게 문의해 주세요."
                ),
            },
        )

    content = (request.POST.get("content") or "").strip()
    if not content:
        return render(
            request,
            "exit_survey.html",
            {
                "survey_allowed": True,
                "error_message": "느낀 점을 한 줄이라도 적어 주세요.",
            },
        )

    log.review_content = content
    log.reviewed_at = timezone.now()
    log.save(update_fields=["review_content", "reviewed_at"])
    request.session.pop("exit_survey_log_id", None)

    return render(request, "exit_success.html")
