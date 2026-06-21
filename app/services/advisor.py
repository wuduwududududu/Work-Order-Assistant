def normalize_tags(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item.strip() for item in value if isinstance(item, str) and item.strip()]


def normalize_suggestion(value: object) -> str:
    if isinstance(value, str) and value.strip():
        return value.strip()
    return "建议人工进一步确认处理方案"
