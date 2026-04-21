"""
Django settings for qr_project project.
"""

from pathlib import Path
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
SECRET_KEY = 'django-insecure-bot_j12td5sog6@=47r-yrqu-o%j4%ec)^l%y)tu5=sn)s%bo&'
DEBUG = True

# 호스트 / CSRF: 핸드폰으로 http://192.168.x.x:8000 접속 시 필요
# PowerShell 예: $env:DJANGO_ALLOWED_HOSTS="192.168.0.10,localhost"
#                 $env:DJANGO_CSRF_TRUSTED_ORIGINS="http://192.168.0.10:8000"
_allowed = os.environ.get("DJANGO_ALLOWED_HOSTS", "").strip()
if _allowed:
    ALLOWED_HOSTS = [h.strip() for h in _allowed.split(",") if h.strip()]
elif DEBUG:
    ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]
else:
    ALLOWED_HOSTS = []

_csrf_origins = os.environ.get("DJANGO_CSRF_TRUSTED_ORIGINS", "").strip()
if _csrf_origins:
    CSRF_TRUSTED_ORIGINS = [o.strip() for o in _csrf_origins.split(",") if o.strip()]
else:
    CSRF_TRUSTED_ORIGINS = [
        "http://127.0.0.1:8000",
        "http://localhost:8000",
    ]


# Application definition
INSTALLED_APPS = [
    'jazzmin',  # 무조건 admin보다 위에!
    'import_export',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',  
    'event',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'qr_project.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'], 
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug', 
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'qr_project.wsgi.application'

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    { 'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator', },
    { 'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator', },
    { 'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator', },
    { 'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator', },
]

LANGUAGE_CODE = 'ko-kr'
TIME_ZONE = 'Asia/Seoul'
USE_I18N = True
USE_TZ = True

# [중요 수정] 정적 파일 경로는 반드시 static/ 이어야 디자인이 깨지지 않습니다.
STATIC_URL = 'static/' 


DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'


# =========================================================
# JAZZMIN 설정 (관리자 페이지 디자인)
# =========================================================

JAZZMIN_SETTINGS = {
    "site_title": "SHIFT-AUTO Admin",
    "site_header": "SHIFT-AUTO",
    "site_brand": "SHIFT-AUTO 관리자",
    "welcome_sign": "관리자 페이지 (Bright Mode)",
    "copyright": "SHIFT-AUTO Ltd",
    "search_model": "auth.User",

    "topmenu_links": [
        {"name": "메인화면 가기",  "url": "/", "new_window": True},
        {"model": "auth.User"},
    ],
    
    "usermenu_links": [ {"model": "auth.user"} ],
    "show_sidebar": True,
    "navigation_expanded": True,
    "icons": {
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
        "event": "fas fa-calendar-alt",
        "event.VisitLog": "fas fa-clipboard-list", # 방문 기록 아이콘 추가
        "event.EventSettings": "fas fa-sliders-h",
    },
    "show_ui_builder": True,
}

# [수정됨] 밝은 테마(Flatly) 적용
JAZZMIN_UI_TWEAKS = {
    "navbar_small_text": False,
    "footer_small_text": False,
    "body_small_text": False,
    "brand_small_text": False,
    "brand_colour": "navbar-white",  # 밝은 브랜드 바
    "accent": "accent-primary",
    "navbar": "navbar-white navbar-light", # 밝은 네비게이션
    "no_navbar_border": False,
    "navbar_fixed": False,
    "layout_boxed": False,
    "footer_fixed": False,
    "sidebar_fixed": True,
    "sidebar": "sidebar-light-primary", # 밝은 사이드바
    "sidebar_nav_small_text": False,
    "sidebar_disable_expand": False,
    "sidebar_nav_child_indent": False,
    "sidebar_nav_compact_style": False,
    "sidebar_nav_legacy_style": False,
    "sidebar_nav_flat_style": False,
    "theme": "flatly",       # [핵심] 밝고 깔끔한 테마
    "dark_mode_theme": None, # 다크 모드 해제
    "button_classes": {
        "primary": "btn-primary",
        "secondary": "btn-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success"
    }
}