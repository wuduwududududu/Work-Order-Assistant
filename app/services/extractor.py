def normalize_urgency(value: str) -> str:
    normalized = (value or "").strip().lower()
    return normalized if normalized in {"low", "medium", "high"} else "medium"


def normalize_escalation(value: object) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"true", "1", "yes", "y", "是"}
    if isinstance(value, int):
        return value != 0
    return False


def clean_text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""
