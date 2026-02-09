from __future__ import annotations

import subprocess
from dataclasses import dataclass
from typing import List


@dataclass
class ActionResult:
    success: bool
    command: List[str]
    output: str


def block_ip(ip_address: str, *, dry_run: bool = True) -> ActionResult:
    command = ["sudo", "iptables", "-A", "INPUT", "-s", ip_address, "-j", "DROP"]
    if dry_run:
        return ActionResult(success=True, command=command, output="dry-run")

    completed = subprocess.run(command, capture_output=True, text=True, check=False)
    output = (completed.stdout or "") + (completed.stderr or "")
    return ActionResult(success=completed.returncode == 0, command=command, output=output)
