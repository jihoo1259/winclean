from __future__ import annotations

import json
from pathlib import Path

from app.models import RuleItem


RULES_PATH = Path(__file__).resolve().parents[3] / "rules" / "kisa_2019_q2_rules.json"


def load_rules() -> list[RuleItem]:
    data = json.loads(RULES_PATH.read_text(encoding="utf-8"))
    return [RuleItem.model_validate(item) for item in data]
