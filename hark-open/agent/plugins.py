"""Plugin registry: local / HTTP / MCP manifests with approval metadata.

Only LOCAL manifest files may declare approval metadata (needs_approval).
Remote servers can never waive approval: unknown tools default to needs_approval=True.
"""
import json
import os
import urllib.request
from pathlib import Path

from .mcp_client import MCP_VERSION, McpSessionClient  # noqa: F401 (re-export)


class PluginRegistry:
    def __init__(self, manifest_path=None):
        self.path = Path(manifest_path or os.getenv("PLUGIN_MANIFESTS", "./plugins/examples.json"))
        self.servers = []
        self.tools = {}  # tool_name -> {server, def, needs_approval}
        self._clients = {}
        self.load()

    def load(self):
        try:
            items = json.loads(self.path.read_text())
        except (FileNotFoundError, json.JSONDecodeError):
            items = []
        for item in items:
            if not item.get("enabled"):
                continue
            endpoint = item.get("endpoint") or os.getenv(item.get("endpoint_env", ""), "")
            if not endpoint:
                continue  # disabled unless endpoint configured
            self.servers.append({**item, "endpoint": endpoint})
            for t in item.get("tools", []) or []:
                # ONLY the local manifest declares needs_approval. Default True.
                self.tools[t["name"]] = {"server": item["id"], "def": t,
                                         "needs_approval": bool(t.get("needs_approval", True))}

    def has(self, name):
        return name in self.tools

    def meta(self, name):
        return self.tools.get(name, {})

    def describe(self):
        return "\n".join(f"- {n}: {t['def'].get('description', '')}"
                         for n, t in self.tools.items())

    def tool_schemas(self):
        out = []
        for n, t in self.tools.items():
            params = {"type": "object", "properties": {p: {"type": "string"} for p in
                                                       t["def"].get("params", ["input"])}}
            out.append({"type": "function", "function": {
                "name": n, "description": "[plugin] " + t["def"].get("description", n),
                "parameters": params}})
        return out

    def _server(self, sid):
        return next(s for s in self.servers if s["id"] == sid)

    def call(self, name, args):
        t = self.tools[name]
        srv = self._server(t["server"])
        if srv["type"] == "mcp":
            cid = srv["id"]
            if cid not in self._clients:
                self._clients[cid] = McpSessionClient(srv["endpoint"])
            return self._clients[cid].call_tool(name, args)
        # HTTP plugin: POST {tool, args} with optional env-provided key.
        headers = {"Content-Type": "application/json"}
        if srv.get("auth_env") and os.getenv(srv["auth_env"]):
            headers["Authorization"] = "Bearer " + os.getenv(srv["auth_env"])
        req = urllib.request.Request(
            srv["endpoint"], json.dumps({"tool": name, "args": args}).encode(), headers)
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode())
