import json
import re

import httpx

from app.config import Settings
from app.schemas.ticket import TicketCreate


class DeepSeekClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def _extract_json(self, content: str) -> dict:
        fenced_match = re.search(r"```json\s*(\{.*?\})\s*```", content, flags=re.S)
        if fenced_match:
            return json.loads(fenced_match.group(1))
        return json.loads(content)

    def analyze_ticket(self, ticket: TicketCreate) -> dict:
        prompt = (
            "你是企业工单分析助手。"
            "请严格返回 JSON，不要输出额外说明。"
            "字段必须包含：category, customer_name, product_name, issue_summary, "
            "error_details, urgency, needs_escalation, tags, suggestion。"
            "category 只能从 产品问题/安装部署/权限账号/售后投诉/其他 中选择。"
            "urgency 只能返回 low/medium/high。"
        )
        payload = {
            "model": self.settings.DEEPSEEK_MODEL,
            "messages": [
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": (
                        f"标题：{ticket.title}\n"
                        f"正文：{ticket.content}\n"
                        f"来源：{ticket.source}\n"
                        f"联系人：{ticket.contact}\n"
                        f"用户优先级：{ticket.submitted_priority}"
                    ),
                },
            ],
            "temperature": 0.2,
        }
        response = httpx.post(
            f"{self.settings.DEEPSEEK_BASE_URL.rstrip('/')}/chat/completions",
            headers={
                "Authorization": f"Bearer {self.settings.DEEPSEEK_API_KEY}",
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=self.settings.REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        content = response.json()["choices"][0]["message"]["content"]
        return self._extract_json(content)
