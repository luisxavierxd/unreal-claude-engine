"""Minimal client for Unreal 5.8's built-in MCP server ("Unreal MCP", plugin ModelContextProtocol),
over plain HTTP, from any shell. The agent does not need to restart to load MCP tools.

    python ue_mcp.py list                                   # top-level tools
    python ue_mcp.py toolsets                               # all toolsets
    python ue_mcp.py describe EditorToolset.EditorAppToolset
    python ue_mcp.py call <Toolset.Name> <ToolName> '<json args>'
    python ue_mcp.py capture X Y Z PITCH YAW [out.png]      # viewport screenshot from a pose

Env: UE_MCP_URL (default http://127.0.0.1:8100/mcp).
"""
import base64, json, os, pathlib, sys, urllib.request

URL = os.environ.get("UE_MCP_URL", "http://127.0.0.1:8100/mcp")
_sid = None


def rpc(method, params=None, notify=False):
    global _sid
    body = {"jsonrpc": "2.0", "method": method}
    if not notify:
        body["id"] = 1
    if params is not None:
        body["params"] = params
    h = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
    if _sid:
        h["Mcp-Session-Id"] = _sid
    with urllib.request.urlopen(urllib.request.Request(URL, json.dumps(body).encode(), h), timeout=900) as r:
        _sid = r.headers.get("Mcp-Session-Id") or _sid
        raw = r.read().decode("utf-8", "replace")
    if notify or not raw.strip():
        return None
    if "data:" in raw:                       # SSE framing
        raw = [l[5:] for l in raw.splitlines() if l.startswith("data:")][-1]
    return json.loads(raw, strict=False)     # UE returns raw control chars inside strings


def init():
    rpc("initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "ue_mcp.py", "version": "1"}})
    rpc("notifications/initialized", notify=True)


def tool(name, args=None):
    """Call a top-level MCP tool; returns the decoded payload (dict/list/str)."""
    r = rpc("tools/call", {"name": name, "arguments": args or {}})
    content = r.get("result", {}).get("content", [])
    text = "".join(c.get("text", "") for c in content if c.get("type") == "text")
    try:
        d = json.loads(text, strict=False)
    except Exception:
        return text
    rv = d.get("returnValue", d) if isinstance(d, dict) else d
    if isinstance(rv, str) and rv[:1] in "[{":
        try:
            return json.loads(rv, strict=False)
        except Exception:
            pass
    return rv


def call(toolset, name, args=None):
    """Call a toolset tool. tool_name is the SHORT name, without the toolset prefix."""
    return tool("call_tool", {"toolset_name": toolset, "tool_name": name, "arguments": args or {}})


def capture(x, y, z, pitch, yaw, out="capture.png"):
    t = {"location": {"x": x, "y": y, "z": z}, "rotation": {"pitch": pitch, "yaw": yaw, "roll": 0},
         "scale": {"x": 1, "y": 1, "z": 1}}
    # 'annotations' has no server-side default: always pass it
    rv = call("EditorToolset.EditorAppToolset", "CaptureViewport",
              {"captureTransform": t,
               "annotations": {"gridSpacing": 0, "gridExtent": 0, "gridHeight": 0, "maxLabelDistance": 0}})
    pathlib.Path(out).write_bytes(base64.b64decode(rv["image"]["data"]))
    return out


if __name__ == "__main__":
    init()
    a = sys.argv[1:]
    if a[0] == "list":
        for t in rpc("tools/list")["result"]["tools"]:
            print(t["name"], "|", (t.get("description") or "")[:100])
    elif a[0] == "toolsets":
        print(tool("list_toolsets"))
    elif a[0] == "describe":
        d = tool("describe_toolset", {"toolset_name": a[1]})
        for t in d.get("tools", []):
            print(t["name"].split(".")[-1], "|", (t.get("description") or "").replace("\n", " ")[:110])
    elif a[0] == "call":
        r = call(a[1], a[2], json.loads(a[3]) if len(a) > 3 else {})
        print(json.dumps(r, ensure_ascii=False, indent=1)[:8000] if not isinstance(r, str) else r[:8000])
    elif a[0] == "capture":
        print(capture(*map(float, a[1:6]), out=a[6] if len(a) > 6 else "capture.png"))
