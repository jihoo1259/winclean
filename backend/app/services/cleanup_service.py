from __future__ import annotations

import os
from pathlib import Path

from app.models import CleanupRequest, CleanupResult


PROTECTED_KEYWORDS = ("windows", "microsoft", "system32", "defender")


def run_cleanup(payload: CleanupRequest) -> CleanupResult:
    executed: list[dict[str, object]] = []
    skipped: list[dict[str, object]] = []

    for action in payload.actions:
        if not action.safe:
            skipped.append({"id": action.id, "reason": "안전하지 않은 항목으로 표시되어 건너뜀"})
            continue

        target = str(action.metadata.get("target", action.label)).lower()
        if any(keyword in target for keyword in PROTECTED_KEYWORDS):
            skipped.append({"id": action.id, "reason": "시스템 필수 구성요소와 연관되어 건너뜀"})
            continue

        if payload.dry_run:
            executed.append({"id": action.id, "status": "dry-run", "message": "실행 예정 항목입니다."})
            continue

        if action.type == "temp_cleanup":
            _cleanup_temp()
            executed.append({"id": action.id, "status": "done", "message": "TEMP 정리를 수행했습니다."})
        elif action.type == "startup_disable":
            executed.append({"id": action.id, "status": "manual", "message": "시작프로그램 비활성화는 후속 구현 지점입니다."})
        else:
            skipped.append({"id": action.id, "reason": "지원되지 않는 정리 작업"})

    summary = f"{len(executed)}개 작업 처리, {len(skipped)}개 작업 건너뜀"
    return CleanupResult(dry_run=payload.dry_run, executed=executed, skipped=skipped, summary=summary)


def _cleanup_temp() -> None:
    temp_dir = Path(os.environ.get("TEMP", ""))
    if not temp_dir.exists():
        return
    for child in temp_dir.iterdir():
        try:
            if child.is_file():
                child.unlink()
        except OSError:
            continue
