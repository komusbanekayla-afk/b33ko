"""Assistant tools: memory, time, files, code."""
import time as _time
from .registry import tool


def tools(ctx):
    def remember(fact):
        ctx.memory.remember(fact)
        return "Saved to memory."

    def recall(query, limit=10):
        return "\n".join(ctx.memory.recall(query, int(limit))) or "(no matches)"

    def current_time():
        return _time.strftime("%Y-%m-%d %H:%M:%S %Z")

    def read_file(path):
        return ctx.confine(path).read_text()[:20000]

    def run_code(code):
        return ctx.sandbox.run_python(code)[:8000]

    s = {"type": "string"}
    return [
        tool("remember", "Save a durable user fact.", {"fact": s}, remember),
        tool("recall", "Search memory.", {"query": s}, recall),
        tool("current_time", "Current date/time.", {}, lambda: current_time()),
        tool("read_file", "Read a workspace file.", {"path": s}, read_file),
        tool("run_code", "Run Python in sandbox.", {"code": s}, run_code),
    ]
