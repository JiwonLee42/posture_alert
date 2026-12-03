"""로그인 시 앱 자동 시작 등록/해제."""
from __future__ import annotations

import plistlib
import subprocess
import sys
from pathlib import Path

APP_ID = "com.jiwon.posture-alert"
APP_NAME = "posture-alert"


def _command() -> list[str]:
    """개발 실행과 PyInstaller 실행을 모두 지원하는 시작 명령."""
    if getattr(sys, "frozen", False):
        return [sys.executable]
    return [sys.executable, "-m", "posture_alert"]


def _mac_plist_path() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{APP_ID}.plist"


def is_enabled() -> bool:
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                               r"Software\\Microsoft\\Windows\\CurrentVersion\\Run") as key:
                winreg.QueryValueEx(key, APP_NAME)
                return True
        except OSError:
            return False
    if sys.platform == "darwin":
        return _mac_plist_path().exists()
    return False


def set_enabled(enabled: bool) -> bool:
    """자동 시작 상태를 반영하고, OS가 지원하지 않으면 False를 반환한다."""
    if sys.platform == "win32":
        import winreg
        path = r"Software\\Microsoft\\Windows\\CurrentVersion\\Run"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, path) as key:
            if enabled:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ,
                                  subprocess.list2cmdline(_command()))
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
        return True
    if sys.platform == "darwin":
        path = _mac_plist_path()
        if enabled:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(plistlib.dumps({
                "Label": APP_ID,
                "ProgramArguments": _command(),
                "RunAtLoad": True,
                "ProcessType": "Interactive",
            }))
        else:
            path.unlink(missing_ok=True)
        return True
    return False
