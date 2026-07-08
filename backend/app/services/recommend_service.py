from __future__ import annotations

from app.models import RecommendationItem, RuleItem, ScanResult


def build_recommendations(scan: ScanResult, rules: list[RuleItem]) -> dict[str, object]:
    recommendations: list[RecommendationItem] = []
    high = medium = low = 0

    for rule in rules:
        matched, reasons = _match_rule(rule.id, scan)
        recommendations.append(
            RecommendationItem(
                rule_id=rule.id,
                title=rule.title,
                risk=rule.risk,
                matched=matched,
                reasons=reasons,
                recommend=rule.recommend,
            )
        )
        if matched:
            if rule.risk == "high":
                high += 1
            elif rule.risk == "medium":
                medium += 1
            else:
                low += 1

    security_score = max(0, 100 - high * 25 - medium * 12 - (10 if scan.defender_enabled else 0))
    performance_score = max(0, 100 - min(scan.running_process_count // 4, 30) - int(scan.ram_usage_percent // 3))

    return {
        "risk_summary": {"high": high, "medium": medium, "low": low},
        "security_score": security_score,
        "performance_score": performance_score,
        "cleanup_item_count": len(scan.cleanup_candidates),
        "recommendations": [item.model_dump() for item in recommendations],
    }


def _match_rule(rule_id: str, scan: ScanResult) -> tuple[bool, list[str]]:
    if rule_id == "KISA-2019-Q2-BLUEKEEP":
        reasons = []
        if scan.rdp_enabled:
            reasons.append("RDP가 활성화되어 있습니다.")
        if scan.windows_update_status != "up_to_date":
            reasons.append("Windows 보안 업데이트 상태가 충분하지 않습니다.")
        return bool(reasons), reasons

    if rule_id == "KISA-2019-Q2-NOTEPAD":
        reasons = []
        if scan.windows_update_status != "up_to_date":
            reasons.append("최신 보안 패치 적용 여부를 확인할 수 없습니다.")
        return bool(reasons), reasons

    if rule_id == "KISA-2019-Q2-RANSOMWARE":
        reasons = []
        if not scan.defender_enabled:
            reasons.append("Microsoft Defender가 비활성화되어 있습니다.")
        if any(item.suspicious for item in scan.startup_programs):
            reasons.append("의심스러운 시작프로그램이 감지되었습니다.")
        return bool(reasons), reasons

    if rule_id == "KISA-2019-Q2-SUPPLYCHAIN":
        reasons = []
        suspicious_oem = [item.name for item in scan.startup_programs if "oem" in item.name.lower() or "asus" in item.name.lower()]
        if suspicious_oem:
            reasons.append(f"OEM 자동 실행 항목이 존재합니다: {', '.join(suspicious_oem)}")
        return bool(reasons), reasons

    return False, []
