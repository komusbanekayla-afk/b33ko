"""MCP JSON-RPC client: initialize, protocol header, session id, notifications,
tools/list, tools/call. Calls before ready are rejected."""
import json
import urllib.request

MCP_VERSION = "2024-11-05"


class McpNotReady(Exception):
    pass


class McpSessionClient:
    def __init__(self, endpoint, timeout=20, opener=None):
        self.endpoint = endpoint
        self.timeout = timeout
        self.session_id = None
        self.ready = False
        self._id = 0
        self._opener = opener or urllib.request.urlopen

    def _rpc(self, method, params=None, notif=False, allow_unready=False):
        if not allow_unready and not self.ready and method not in (
                "initialize", "notifications/initialized"):
            raise McpNotReady("MCP call before ready: run initialize() first")
        self._id += 1
        body = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            body["params"] = params
        if not notif:
            body["id"] = self._id
        headers = {"Content-Type": "application/json", "MCP-Protocol-Version": MCP_VERSION}
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        req = urllib.request.Request(self.endpoint, json.dumps(body).encode(), headers)
        with self._opener(req, timeout=self.timeout) as r:
            sid = r.headers.get("Mcp-Session-Id") if hasattr(r, "headers") else None
            if sid:
                self.session_id = sid
            if notif:
                return {}
            return json.loads(r.read().decode())

    def initialize(self):
        resp = self._rpc("initialize", {"protocolVersion": MCP_VERSION, "capabilities": {},
                                        "clientInfo": {"name": "hark-open", "version": "1.0"}},
                         allow_unready=True)
        self._rpc("notifications/initialized", notif=True, allow_unready=True)
        self.ready = True
        return resp

    def ensure(self):
        if not self.ready:
            self.initialize()
        return self.session_id

    def list_tools(self):
        self.ensure()
        return self._rpc("tools/list")

    def call_tool(self, name, args):
        self.ensure()
        return self._rpc("tools/call", {"name": name, "arguments": args or {}})
