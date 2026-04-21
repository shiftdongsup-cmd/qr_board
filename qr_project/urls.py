from django.contrib import admin
from django.urls import path
from django.views.generic import RedirectView

from event import views

urlpatterns = [
    path("admin/", admin.site.urls),
    # 구 단일 QR 주소: 승선명부로 유도
    path("", views.home_redirect, name="home_redirect"),
    path(
        "entry/",
        RedirectView.as_view(pattern_name="boarding_form", permanent=False),
    ),
    path(
        "review-submit/",
        RedirectView.as_view(pattern_name="exit_form", permanent=False),
    ),
    # QR A — 승선명부 (배 타기 전)
    path("boarding/", views.boarding_form, name="boarding_form"),
    path("boarding/submit/", views.boarding_submit, name="boarding_submit"),
    path("boarding/result/", views.boarding_result, name="boarding_result"),
    # QR B — 전하고 싶은 내용 (하선 후)
    path("exit/", views.exit_survey_form, name="exit_form"),
    path("exit/submit/", views.exit_submit, name="exit_submit"),
]
