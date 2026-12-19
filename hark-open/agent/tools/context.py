"""Shared tool context: memory, sandbox, workspace, llm factory, depth."""
import os
from pathlib import Path


class Context:
    def __init__(self, memory=None, sandbox=None, llm_factory=None, depth=0, workspace=None):
        self.memory = memory
        self.sandbox = sandbox
        self.llm_factory = llm_factory or (lambda: None)
        self.depth = depth
        ws = Path(workspace or os.getenv("HARK_WORKSPACE", "./workspace")).resolve()
        ws.mkdir(parents=True, exist_ok=True)
        self.workspace = ws

    def confine(self, path):
        """Resolve path inside workspace; raise on escape (incl. symlinks)."""
        from ..security import confine
        return confine(self.workspace, path)
