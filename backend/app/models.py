from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


RiskLevel = Literal["high", "medium", "low"]


class StartupItem(BaseModel):
    name: str
    command: str
    location: str
    suspicious: bool = False
    safe_to_disable: bool = True


class InstalledProgram(BaseModel):
    name: str
    version: str | None = None
    publisher: str | None = None


class ScanResult(BaseModel):
    source: Literal["live", "mock"]
    windows_version: str
    windows_build: str
    windows_update_status: str
    defender_enabled: bool
    rdp_enabled: bool
    startup_programs: list[StartupItem]
    installed_programs: list[InstalledProgram]
    running_process_count: int
    ram_usage_percent: float
    cleanup_candidates: list[dict[str, Any]]
    admin_required_checks: list[str] = Field(default_factory=list)


class RuleItem(BaseModel):
    id: str
    title: str
    keyword: str
    risk: RiskLevel
    check: str
    recommend: str


class RecommendationItem(BaseModel):
    rule_id: str
    title: str
    risk: RiskLevel
    matched: bool
    reasons: list[str]
    recommend: str


class CleanupAction(BaseModel):
    id: str
    label: str
    type: Literal["startup_disable", "temp_cleanup"]
    admin_required: bool = False
    safe: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)


class CleanupRequest(BaseModel):
    dry_run: bool = True
    actions: list[CleanupAction]


class CleanupResult(BaseModel):
    dry_run: bool
    executed: list[dict[str, Any]]
    skipped: list[dict[str, Any]]
    summary: str
