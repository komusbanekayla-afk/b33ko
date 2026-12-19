"""Coding tools: write code, run tests, allow-listed commands."""
import os
import subprocess
from .registry import tool

from ..security import check_command as _check_command


def tools(ctx):
    def write_code(path, content):
        p = ctx.confine(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content)
        return f"Wrote {path} ({len(content)} chars)."

    def run_tests(target="."):
        p = ctx.confine(target)
        proc = subprocess.run(["python3", "-m", "unittest", "discover", "-s", str(p)],
                              capture_output=True, text=True, timeout=120, cwd=str(ctx.workspace))
        return (proc.stdout + proc.stderr)[-4000:] or "(no output)"

    def run_command(cmd):
        parts = str(cmd).split()
        denied = _check_command(parts)
        if denied:
            return denied
        proc = subprocess.run(parts, capture_output=True, text=True, timeout=60,
                              cwd=str(ctx.workspace), shell=False)
        return (proc.stdout + proc.stderr)[-4000:] or "(no output)"

    s = {"type": "string"}
    return [
        tool("write_code", "Write a workspace file.", {"path": s, "content": s}, write_code),
        tool("run_tests", "Run unittest discovery.", {}, lambda: run_tests()),
        tool("run_command", "Allow-listed command, no shell.", {"cmd": s}, run_command),
    ]
