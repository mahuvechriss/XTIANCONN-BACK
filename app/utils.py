import re


def normalize_phone(raw: str) -> str:
    """Normalize Tanzanian numbers to +255XXXXXXXXX."""
    s = re.sub(r"[^\d+]", "", raw.strip())
    if s.startswith("+"):
        return s
    if s.startswith("0") and len(s) == 10:
        return "+255" + s[1:]
    if s.startswith("255"):
        return "+" + s
    if len(s) == 9:  # bare 7XXXXXXXX
        return "+255" + s
    return s
