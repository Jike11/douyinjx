from re import Match, compile

URL_PATTERN = compile(r"(https?://[^\s\"<>\\^`{|}，。；！？、【】《》]+)")
DETAIL_PATTERNS = [
    compile(r"https://www\.douyin\.com/(?:video|note|slides)/(\d{19})"),
    compile(r"https://www\.iesdouyin\.com/share/(?:video|note|slides)/(\d{19})"),
    compile(r"modal_id=(\d{19})"),
    compile(r"\b(\d{19})\b"),
]


def extract_first_url(text: str) -> str | None:
    match: Match[str] | None = URL_PATTERN.search(text)
    return match.group(1) if match else None


def extract_aweme_id(text: str) -> str | None:
    for pattern in DETAIL_PATTERNS:
        match = pattern.search(text)
        if match:
            return match.group(1)
    return None
