#!/usr/bin/env python3
"""stdio-мост к Unreal MCP для прогонов бенча.

Unreal MCP живёт внутри открытого редактора (HTTP, по умолчанию
http://127.0.0.1:8000/mcp). Агент открывает редактор посреди сессии, а Codex
подключает MCP только на старте и потом не переподключается. Мост стартует
вместе с агентом, сразу отдаёт четыре мета-инструмента Unreal и передаёт
вызовы в редактор, когда тот запущен. Пока редактора нет, вызов возвращает
ошибку с командой запуска.

Только стандартная библиотека: запускается системным python3.
"""
import json
import os
import sys
import threading
import urllib.error
import urllib.request

URL = os.environ.get("UNREAL_MCP_URL", "http://127.0.0.1:8000/mcp")
CALL_TIMEOUT = float(os.environ.get("UNREAL_MCP_TIMEOUT", "900"))
EDITOR_APP = "/Users/Shared/Epic Games/UE_5.9/Engine/Binaries/Mac/UnrealEditor.app"

# Снимок tools/list редактора 5.9 в режиме поиска инструментов (по умолчанию).
# Нужен, чтобы инструменты были видны агенту до запуска редактора.
SNAPSHOT_TOOLS = [
    {
        "name": "call_tool",
        "description": "Call a tool by name. Provide toolset_name to call a toolset tool, or omit it to call a top-level MCP tool. Use list_toolsets, describe_toolsets, and describe_tools to discover available tools and their input schemas.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "toolset_name": {"type": "string", "description": "Optional. Name of the toolset containing the tool. Omit to call a top-level MCP tool. Use list_toolsets to discover toolset names."},
                "tool_name": {"type": "string", "description": "For a toolset tool named Toolset.Tool, pass toolset_name=Toolset and tool_name=Tool or tool_name=Toolset.Tool. For a top-level tool, use its complete name and omit toolset_name. Use describe_toolsets for tool names and describe_tools for input schemas."},
                "arguments": {"type": "object", "description": "Arguments to pass to the tool. Must match the tool's input schema. Defaults to an empty object."},
            },
            "required": ["tool_name"],
        },
    },
    {
        "name": "describe_tools",
        "description": "Get complete schemas for the listed tools. Use ToolsetName.ToolName for toolset tools, or a bare name for a top-level MCP tool. Returns {\"tools\": {name: descriptor}, \"errors\": {name: message}}.",
        "inputSchema": {
            "type": "object",
            "properties": {"tool_names": {"type": "array", "items": {"type": "string", "minLength": 1}, "minItems": 1}},
            "required": ["tool_names"],
        },
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "describe_toolsets",
        "description": "Get detailed information about one or more toolsets, including tool names and descriptions. Schemas are omitted by default. Set include_schemas to true to include input and output schemas, or use describe_tools for individual tools. Returns {\"toolsets\": {name: schema}, \"errors\": {name: message}}.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "toolset_names": {"type": "array", "items": {"type": "string"}, "description": "Names of the toolsets to describe. Use list_toolsets to see available names."},
                "include_schemas": {"type": "boolean", "description": "Include input and output schemas. Defaults to false."},
            },
            "required": ["toolset_names"],
        },
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "list_toolsets",
        "description": "List all available toolsets with names and descriptions.",
        "inputSchema": {"type": "object", "properties": {}},
        "annotations": {"readOnlyHint": True},
    },
]

INSTRUCTIONS = (
    "Bridge to the Unreal Editor's built-in MCP server (Unreal Engine 5.9) at " + URL + ". "
    "Tool calls work only while an Unreal Editor with the MCP server is running. "
    "The project must enable the plugins ModelContextProtocol and AllToolsets. "
    "Launch the editor with: open -n -a '" + EDITOR_APP + "' --args /absolute/path/Project.uproject "
    "-ModelContextProtocolStartServer"
)

NOT_RUNNING = (
    "Unreal Editor MCP server is not reachable at " + URL + ". Start the editor for your project, for example: "
    "open -n -a '" + EDITOR_APP + "' --args /absolute/path/Project.uproject -ModelContextProtocolStartServer "
    "(the .uproject must enable the plugins ModelContextProtocol and AllToolsets), wait until it has loaded, then retry."
)

out_lock = threading.Lock()


def send(msg):
    with out_lock:
        sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
        sys.stdout.flush()


class EditorDown(Exception):
    pass


class Upstream:
    """Сессия Streamable HTTP с редактором. Переоткрывается после перезапуска редактора."""

    def __init__(self):
        self.lock = threading.Lock()
        self.session = None
        self.protocol = "2025-06-18"

    def _post(self, payload, session, timeout):
        req = urllib.request.Request(URL, data=json.dumps(payload).encode(), method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json, text/event-stream")
        req.add_header("MCP-Protocol-Version", self.protocol)
        if session:
            req.add_header("Mcp-Session-Id", session)
        try:
            resp = urllib.request.urlopen(req, timeout=timeout)
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                raise LookupError(e.code)  # сессия устарела: редактор перезапускали
            raise EditorDown(str(e))
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as e:
            raise EditorDown(str(e))
        with resp:
            sid = resp.headers.get("Mcp-Session-Id")
            ctype = resp.headers.get("Content-Type", "")
            body = resp.read().decode("utf-8", "replace")
        return sid, self._parse(body, ctype, payload.get("id"))

    @staticmethod
    def _parse(body, ctype, want_id):
        if want_id is None:
            return None
        if "text/event-stream" not in ctype:
            return json.loads(body) if body.strip() else None
        found = None
        for event in body.split("\n\n"):
            data = "\n".join(l[5:].lstrip() for l in event.splitlines() if l.startswith("data:"))
            if not data:
                continue
            try:
                msg = json.loads(data)
            except ValueError:
                continue
            if isinstance(msg, dict) and msg.get("id") == want_id:
                found = msg
        return found

    def _open(self):
        init = {"jsonrpc": "2.0", "id": "bridge-init", "method": "initialize",
                "params": {"protocolVersion": self.protocol, "capabilities": {},
                           "clientInfo": {"name": "unreal-mcp-bridge", "version": "1"}}}
        sid, _ = self._post(init, None, 30)
        self._post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid, 30)
        self.session = sid

    def request(self, method, params, timeout):
        for attempt in (1, 2):
            with self.lock:
                if self.session is None:
                    self._open()
                session = self.session
            try:
                _, msg = self._post({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, session, timeout)
                return msg
            except LookupError:
                with self.lock:
                    if self.session == session:
                        self.session = None
                if attempt == 2:
                    raise EditorDown("session rejected twice")
            except EditorDown:
                with self.lock:
                    self.session = None
                raise


upstream = Upstream()


def handle(msg):
    mid, method, params = msg.get("id"), msg.get("method"), msg.get("params") or {}
    if mid is None:
        return  # уведомления клиента редактору не нужны
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": params.get("protocolVersion", "2025-06-18"),
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "unreal-mcp", "version": "bridge-1"},
            "instructions": INSTRUCTIONS}})
    elif method == "ping":
        send({"jsonrpc": "2.0", "id": mid, "result": {}})
    elif method == "tools/list":
        send({"jsonrpc": "2.0", "id": mid, "result": {"tools": SNAPSHOT_TOOLS}})
    elif method == "tools/call":
        try:
            reply = upstream.request("tools/call", params, CALL_TIMEOUT)
        except EditorDown:
            send({"jsonrpc": "2.0", "id": mid, "result": {
                "content": [{"type": "text", "text": NOT_RUNNING}], "isError": True}})
            return
        if not reply:
            send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32603, "message": "empty reply from Unreal Editor"}})
            return
        reply["id"] = mid
        send(reply)
    else:
        send({"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": "method not supported: " + str(method)}})


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            continue
        threading.Thread(target=handle, args=(msg,), daemon=True).start()


if __name__ == "__main__":
    main()
