from __future__ import annotations

import os
import platform
import subprocess
from pathlib import Path

import psutil

from app.models import InstalledProgram, ScanResult, StartupItem


SUSPICIOUS_KEYWORDS = ("update", "helper", "agent", "remote", "oem", "asus", "support")


def get_scan_result(mock: bool = False) -> ScanResult:
    if mock or platform.system() != "Windows":
        return _mock_scan_result()
    return _live_scan_result()


def _mock_scan_result() -> ScanResult:
    startup_items = [
        StartupItem(
            name="OEM Update Helper",
            command="C:\\Program Files\\OEM\\update-helper.exe",
            location="HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run",
            suspicious=True,
            safe_to_disable=True,
        ),
        StartupItem(
            name="Cloud Backup Agent",
            command="C:\\Program Files\\Backup\\agent.exe",
            location="Startup Folder",
            suspicious=False,
            safe_to_disable=True,
        ),
    ]
    return ScanResult(
        source="mock",
        windows_version="Windows 11 Pro",
        windows_build="22631",
        windows_update_status="updates_missing",
        defender_enabled=False,
        rdp_enabled=True,
        startup_programs=startup_items,
        installed_programs=[
            InstalledProgram(name="Microsoft Edge", version="126.0", publisher="Microsoft"),
            InstalledProgram(name="OEM Device Center", version="3.2.1", publisher="OEM Vendor"),
            InstalledProgram(name="Remote Support Tool", version="5.4.0", publisher="Remote Inc"),
        ],
        running_process_count=143,
        ram_usage_percent=72.4,
        cleanup_candidates=_build_cleanup_candidates(startup_items),
        admin_required_checks=["Windows Update query", "RDP registry check"],
    )


def _live_scan_result() -> ScanResult:
    startup_items = _read_startup_programs()
    windows_version, windows_build = _get_windows_version()
    update_status = _get_windows_update_status()
    defender_enabled = _get_defender_status()
    rdp_enabled = _get_rdp_status()
    installed_programs = _get_installed_programs()
    ram_usage = psutil.virtual_memory().percent
    process_count = len(psutil.pids())
    admin_checks = []
    if update_status == "unknown":
        admin_checks.append("Windows Update query")
    if rdp_enabled is False:
        pass
    return ScanResult(
        source="live",
        windows_version=windows_version,
        windows_build=windows_build,
        windows_update_status=update_status,
        defender_enabled=defender_enabled,
        rdp_enabled=rdp_enabled,
        startup_programs=startup_items,
        installed_programs=installed_programs,
        running_process_count=process_count,
        ram_usage_percent=round(ram_usage, 1),
        cleanup_candidates=_build_cleanup_candidates(startup_items),
        admin_required_checks=admin_checks,
    )


def _run_powershell(command: str) -> str:
    completed = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True,
        check=False,
    )
    return completed.stdout.strip()


def _get_windows_version() -> tuple[str, str]:
    version = platform.platform()
    build = platform.version()
    return version, build


def _get_windows_update_status() -> str:
    output = _run_powershell(
        "(New-Object -ComObject Microsoft.Update.AutoUpdate).Results.LastInstallationSuccessDate"
    )
    return "up_to_date" if output else "unknown"


def _get_defender_status() -> bool:
    output = _run_powershell("(Get-MpComputerStatus).AMServiceEnabled")
    return output.lower() == "true"


def _get_rdp_status() -> bool:
    output = _run_powershell(
        "(Get-ItemProperty 'HKLM:\\System\\CurrentControlSet\\Control\\Terminal Server').fDenyTSConnections"
    )
    return output.strip() == "0"


def _read_startup_programs() -> list[StartupItem]:
    items: list[StartupItem] = []
    commands = [
        (
            "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run",
            "Get-ItemProperty 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Run' | ConvertTo-Json",
        ),
        (
            "HKLM\\Software\\Microsoft\\Windows\\CurrentVersion\\Run",
            "Get-ItemProperty 'HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Run' | ConvertTo-Json",
        ),
    ]
    for location, command in commands:
        output = _run_powershell(command)
        if not output:
            continue
        for line in output.splitlines():
            line = line.strip()
            if not line or ":" not in line or line.startswith("{") or line.startswith("}"):
                continue
            key, value = line.split(":", 1)
            name = key.strip(' ",')
            if name.startswith("PS"):
                continue
            cmd = value.strip(' ",')
            lowered = f"{name} {cmd}".lower()
            items.append(
                StartupItem(
                    name=name,
                    command=cmd,
                    location=location,
                    suspicious=any(keyword in lowered for keyword in SUSPICIOUS_KEYWORDS),
                    safe_to_disable=True,
                )
            )
    startup_dir = Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / "Startup"
    if startup_dir.exists():
        for file in startup_dir.iterdir():
            items.append(
                StartupItem(
                    name=file.stem,
                    command=str(file),
                    location="Startup Folder",
                    suspicious=any(keyword in file.stem.lower() for keyword in SUSPICIOUS_KEYWORDS),
                    safe_to_disable=True,
                )
            )
    return items


def _get_installed_programs() -> list[InstalledProgram]:
    output = _run_powershell(
        "Get-ItemProperty HKLM:\\Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*,"
        "HKLM:\\Software\\WOW6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\* | "
        "Where-Object { $_.DisplayName } | Select-Object -First 25 DisplayName, DisplayVersion, Publisher | ConvertTo-Json"
    )
    if not output:
        return []
    try:
        import json

        data = json.loads(output)
    except Exception:
        return []
    if isinstance(data, dict):
        data = [data]
    return [
        InstalledProgram(
            name=item.get("DisplayName", "Unknown"),
            version=item.get("DisplayVersion"),
            publisher=item.get("Publisher"),
        )
        for item in data
    ]


def _build_cleanup_candidates(startup_items: list[StartupItem]) -> list[dict[str, object]]:
    candidates = [
        {
            "id": f"startup::{item.name}",
            "label": f"자동 시작 비활성화: {item.name}",
            "type": "startup_disable",
            "admin_required": item.location.startswith("HKLM"),
            "safe": item.safe_to_disable,
            "target": item.command,
        }
        for item in startup_items
        if item.safe_to_disable
    ]
    candidates.append(
        {
            "id": "temp::user",
            "label": "사용자 TEMP 폴더 정리",
            "type": "temp_cleanup",
            "admin_required": False,
            "safe": True,
            "target": os.environ.get("TEMP", "%TEMP%"),
        }
    )
    return candidates
