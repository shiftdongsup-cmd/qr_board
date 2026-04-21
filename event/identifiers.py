import re


def normalize_phone(raw: str) -> str:
    """전화번호: 숫자만 남김 (서버 연결·중복 판별용)."""
    return re.sub(r"\D", "", raw or "")


def normalize_name(raw: str) -> str:
    """이름: 앞뒤 공백 제거, 연속 공백 하나로 (표시·비교용)."""
    s = (raw or "").strip()
    s = re.sub(r"\s+", " ", s)
    return s
