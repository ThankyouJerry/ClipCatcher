"""Local, bounded failure reports without access-bearing URLs or credentials."""
from datetime import datetime, timezone
import os
import re
from core.app_tools import get_app_support_dir


def sanitize_error(text):
    text = str(text)
    text = re.sub(r'https?://[^\s<>"\']+', '[URL removed]', text, flags=re.I)
    text = re.sub(r'(?im)\b(cookie|authorization|proxy-authorization)\s*[:=][^\r\n]*', r'\1: [removed]', text)
    text = re.sub(r'(?i)\b(NID_AUT|NID_SES|access_token|refresh_token|password|token|signature|key)\s*[:=]\s*[^\s;,]+', r'\1=[removed]', text)
    return text[-12000:]


def annotate_hls_compat_error(text):
    """Identify the known FFmpeg HLS MPEG-4 fragment mismatch, not auth errors."""
    text = str(text)
    if text.startswith("빠른 다시보기 HLS의 .m4v 조각"):
        return sanitize_error(text)
    lower = text.lower()
    if ('mismatches allowed extensions' in lower and 'mov,mp4' in lower
            and re.search(r'\.m4v(?:[?\s\"\']|$)', lower)):
        return ("빠른 다시보기 HLS의 .m4v 조각과 FFmpeg의 MP4 형식 검사 불일치입니다. "
                "접근 권한 문제가 확인된 것은 아닙니다. 일반 다시보기로 변환된 후 "
                "영상 정보를 새로 불러와 같은 구간을 다시 시도해주세요. "
                "보안 검사는 변경하지 않았습니다.\n" + sanitize_error(text))
    return sanitize_error(text)


def save_error_report(text):
    """Return a new local report path, or None without hiding the original error."""
    safe = sanitize_error(text)
    try:
        directory = get_app_support_dir() / 'logs'
        directory.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc)
        path = directory / ('download-error-' + stamp.strftime('%Y%m%dT%H%M%S%fZ') + '.txt')
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            stream.write(stamp.isoformat() + '\n' + safe + '\n')
        return str(path)
    except OSError:
        return None
