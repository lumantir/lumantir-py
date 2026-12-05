"""A fake Lumantir MCP endpoint for the tests: same wire format, synthetic data."""
from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

FIX = json.loads((Path(__file__).parent / "fixtures.json").read_text(encoding="utf-8"))
KEY = "lum_test_key"
PAID = {"ceu", "navios", "tensao"}


class FakeServer:
    def __init__(self, plan: str = "entry", sse: bool = False):
        self.plan, self.sse, self.calls = plan, sse, []
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
                outer.calls.append({"headers": dict(self.headers), "body": body})
                if self.headers.get("Authorization") != f"Bearer {KEY}":
                    return self._send(401, {"error": "invalid_token"})
                name = body["params"]["name"]
                args = body["params"].get("arguments") or {}
                self._send(200, {"jsonrpc": "2.0", "id": body.get("id"), "result": outer.answer(name, args)})

            def _send(self, status, obj):
                if outer.sse and status == 200:
                    raw = ("event: message\ndata: " + json.dumps(obj) + "\n\n").encode()
                    ctype = "text/event-stream"
                else:
                    raw, ctype = json.dumps(obj).encode(), "application/json"
                self.send_response(status)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}/mcp"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def answer(self, name: str, args: dict) -> dict:
        def err(t):
            return {"content": [{"type": "text", "text": t}], "isError": True}
        if name == "e_se":
            return err("Unknown tool: e_se")
        if name in PAID and self.plan == "entry":
            return err(f"The `{name}` tool requires a paid plan (Agents or MCP Business). See plans at https://lumantir.com/en/agente/")
        key = name
        if name == "guerras" and args.get("pais"):
            key = "guerras_pais" if args["pais"].lower() in ("taiwan", "twn") else "guerras_sem"
        if name == "mercados" and args.get("busca") and args["busca"].lower() not in ("gold", "oil"):
            key = "mercados_vazio"
        if name == "previsoes" and args.get("busca") and args["busca"].lower() not in ("oil", "strait", "shipping"):
            key = "previsoes_vazio"
        data = dict(FIX[key])
        data["licenca"] = {"ref": "test"}
        return {"content": [{"type": "text", "text": json.dumps(data)}], "isError": False}

    def tools(self) -> list[str]:
        return [c["body"]["params"]["name"] for c in self.calls]

    def close(self):
        self.httpd.shutdown()
