import re
_RE_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_RE_URL = re.compile(r"https?://[^\s，。；、）)]+")
_RE_PATH_WIN = re.compile(r"[A-Za-z]:[\\/][^\s，。；、）)]*")
_RE_PATH_UNIX = re.compile(r"(?<![A-Za-z0-9])/(?:[\w.~-]+/){1,}[\w.~-]*")
_RE_IP = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
_RE_PHONE = re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")
_RE_TOKEN = re.compile(r"\b(?:sk-|ghp_|gho_|xox[bp]-|AKIA)[A-Za-z0-9_\-]{8,}\b")
_RE_HEX = re.compile(r"\b[A-Fa-f0-9]{24,}\b")
_RE_LONGNUM = re.compile(r"\b\d{12,}\b")
_RE_MENTION = re.compile(r"@[\w\u4e00-\u9fff-]{1,20}")


def redact(text, extra=None):
    if text is None:
        return ""
    t = str(text)
    t = _RE_EMAIL.sub("[邮箱]", t)
    t = _RE_URL.sub("[链接]", t)
    t = _RE_PATH_WIN.sub("[路径]", t)
    t = _RE_PATH_UNIX.sub("[路径]", t)
    t = _RE_TOKEN.sub("[令牌]", t)
    t = _RE_IP.sub("[IP]", t)
    t = _RE_PHONE.sub("[号码]", t)
    t = _RE_HEX.sub("[串]", t)
    t = _RE_LONGNUM.sub("[长串]", t)
    t = _RE_MENTION.sub("[提及]", t)
    for w in (extra or []):
        w = w.strip()
        if w:
            t = t.replace(w, "[已隐藏]")
    return t


