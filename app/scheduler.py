from __future__ import annotations

import subprocess
from dataclasses import dataclass

from .config import Settings


@dataclass
class TaskStatus:
    exists: bool
    raw: str = ""


def get_task_status(settings: Settings) -> TaskStatus:
    result = subprocess.run(
        ["schtasks.exe", "/Query", "/TN", settings.task_name, "/FO", "LIST"],
        capture_output=True,
        text=True,
    )
    return TaskStatus(exists=result.returncode == 0, raw=result.stdout + result.stderr)
