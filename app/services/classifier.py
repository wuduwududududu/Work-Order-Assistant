CATEGORIES = {"产品问题", "安装部署", "权限账号", "售后投诉", "其他"}


def normalize_category(value: str) -> str:
    return value.strip() if value and value.strip() in CATEGORIES else "其他"


def normalize_priority(value: str) -> str:
    if not value:
        return "medium"
    mapping = {
        "p0": "high",
        "p1": "high",
        "high": "high",
        "urgent": "high",
        "p2": "medium",
        "medium": "medium",
        "normal": "medium",
        "p3": "low",
        "low": "low",
    }
    return mapping.get(value.strip().lower(), "medium")
