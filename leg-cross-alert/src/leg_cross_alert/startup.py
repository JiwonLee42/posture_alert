from __future__ import annotations

import plistlib
import subprocess
import sys
from pathlib import Path

APP_NAME = "leg-cross-alert"
APP_ID = "com.jiwon.leg-cross-alert"


def _command() -> list[str]:
    return [sys.executable] if getattr(sys, "frozen", False) else [sys.executable, "-m", "leg_cross_alert"]


def _plist() -> Path:
    return Path.home() / "Library" / "LaunchAgents" / f"{APP_ID}.plist"


def is_enabled() -> bool:
    if sys.platform == "win32":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as key:
                winreg.QueryValueEx(key, APP_NAME)
                return True
        except OSError:
            return False
    return sys.platform == "darwin" and _plist().exists()


def set_enabled(enabled: bool) -> bool:
    if sys.platform == "win32":
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as key:
            if enabled:
                winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, subprocess.list2cmdline(_command()))
            else:
                try:
                    winreg.DeleteValue(key, APP_NAME)
                except FileNotFoundError:
                    pass
        return True
    if sys.platform == "darwin":
        path = _plist()
        if enabled:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(plistlib.dumps({"Label": APP_ID, "ProgramArguments": _command(), "RunAtLoad": True}))
        else:
            path.unlink(missing_ok=True)
        return True
    return False
