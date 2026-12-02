#!/usr/bin/env python3
"""
PipingMentor AI - Cloud & Local AI gateway (Python 3.8+, standard library only).
"""
import json, os, sys, time, ssl, urllib.request, urllib.error, mimetypes, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP_DIR = HERE.parent
VERSION = "1.0.0"

def load_config():
    cfg = {}
    for p in (APP_DIR / "ai_config.env", HERE / "ai_config.env"):
        if p.exists():
            for line in p.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                cfg[k.strip()] = v.strip().strip('"').strip("'")
            break
    for k in ("AI_PROVIDER", "AI_MODEL", "ANTHROPIC_API_KEY", "AI_BASE_URL", "AI_API_KEY", "AI_VISION", "AI_MAX_TOKENS", "PORT", "AI_TIMEOUT"):
        if os.environ.get(k):
            cfg[k] = os.environ[k]
    cfg.setdefault("AI_PROVIDER", "anthropic")
    cfg.setdefault("AI_VISION", "true")
    cfg.setdefault("AI_MAX_TOKENS", "4096")
    cfg.setdefault("PORT", "8765")
    cfg.setdefault("AI_TIMEOUT", "240")
    return cfg

CFG = load_config()

def configured():
    p = CFG.get("AI_PROVIDER", "anthropic")
    if not CFG.get("AI_MODEL"):
        return False, "AI_MODEL is not set"
    if p == "anthropic" and not CFG.get("ANTHROPIC_API_KEY"):
        return False, "ANTHROPIC_API_KEY is not set"
    if p == "openai_compatible" and not CFG.get("AI_BASE_URL"):
        return False, "AI_BASE_URL is not set"
    if p not in ("anthropic", "openai_compatible"):
        return False, "AI_PROVIDER must be anthropic or openai_compatible"
    return True, ""

def http_json(url, payload, headers, timeout):
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"content-type": "application/json", **headers}, method="POST")
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:600]
        raise RuntimeError(f"AI service returned HTTP {e.code}: {body}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Could not reach the AI service: {e.reason}")

def call_model(req):
    provider = CFG["AI_PROVIDER"]
    max_tokens = int(req.get("max_tokens") or CFG["AI_MAX_TOKENS"])
    timeout = int(CFG["AI_TIMEOUT"])
    temperature = req.get("temperature", 0.2)
    msgs = req.get("messages") or []
    if CFG.get("AI_VISION", "true").lower() != "true":
        for m in msgs:
            if isinstance(m.get("content"), list) and any(c.get("type") == "image" for c in m["content"]):
                raise RuntimeError("The configured model has image reading switched off (AI_VISION=false).")
    if provider == "anthropic":
        base = (CFG.get("AI_BASE_URL") or "https://api.anthropic.com").rstrip("/")
        out_msgs = []
        for m in msgs:
            content = m["content"]
            if isinstance(content, list):
                conv = []
                for c in content:
                    if c.get("type") == "image":
                        conv.append({"type": "image", "source": {"type": "base64", "media_type": c.get("media_type", "image/jpeg"), "data": c["data"]}})
                    else:
                        conv.append({"type": "text", "text": c.get("text", "")})
                content = conv
            out_msgs.append({"role": m["role"], "content": content})
        payload = {"model": CFG["AI_MODEL"], "max_tokens": max_tokens, "messages": out_msgs, "temperature": temperature}
        if req.get("system"):
            payload["system"] = req["system"]
        j = http_json(base + "/v1/messages", payload, {"x-api-key": CFG["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"}, timeout)
        text = "".join(b.get("text", "") for b in j.get("content", []) if b.get("type") == "text")
        return {"text": text, "stop_reason": j.get("stop_reason"), "usage": j.get("usage", {})}
    else:
        base = CFG["AI_BASE_URL"].rstrip("/")
        out_msgs = []
        if req.get("system"):
            out_msgs.append({"role": "system", "content": req["system"]})
        for m in msgs:
            content = m["content"]
            if isinstance(content, list):
                conv = []
                for c in content:
                    if c.get("type") == "image":
                        conv.append({"type": "image_url", "image_url": {"url": f"data:{c.get('media_type','image/jpeg')};base64,{c['data']}"}})
                    else:
                        conv.append({"type": "text", "text": c.get("text", "")})
                content = conv
            out_msgs.append({"role": m["role"], "content": content})
        headers = {}
        if CFG.get("AI_API_KEY"):
            headers["authorization"] = "Bearer " + CFG["AI_API_KEY"]
        payload = {"model": CFG["AI_MODEL"], "messages": out_msgs, "max_tokens": max_tokens, "temperature": temperature}
        j = http_json(base + "/chat/completions", payload, headers, timeout)
        text = j["choices"][0]["message"]["content"] or ""
        return {"text": text, "stop_reason": j["choices"][0].get("finish_reason"), "usage": j.get("usage", {})}

class Handler(BaseHTTPRequestHandler):
    server_version = "PipingMentorAI/" + VERSION

    def log_message(self, fmt, *args):
        sys.stdout.write("[%s] %s\n" % (time.strftime("%H:%M:%S"), fmt % args))

    def cors(self):
        origin = self.headers.get("Origin") or "*"
        self.send_header("Access-Control-Allow-Origin", origin)
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "content-type")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        self.send_header("Vary", "Origin")

    def send_json(self, code, obj):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.cors()
        self.send_header("content-type", "application/json; charset=utf-8")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.cors()
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/ai/status":
            ok, why = configured()
            return self.send_json(200, {"server": VERSION, "configured": ok, "reason": why, "provider": CFG.get("AI_PROVIDER"),
                                        "model": CFG.get("AI_MODEL", ""), "vision": CFG.get("AI_VISION", "true").lower() == "true"})
        if path in ("/", "/index.html"):
            path = "/PipingMentor_AI.html"
        target = (APP_DIR / path.lstrip("/")).resolve()
        if APP_DIR not in target.parents or not target.is_file() or target.name.endswith(".env") or "server" in target.relative_to(APP_DIR).parts:
            return self.send_json(404, {"error": "Not found"})
        body = target.read_bytes()
        self.send_response(200)
        self.cors()
        self.send_header("content-type", mimetypes.guess_type(str(target))[0] or "application/octet-stream")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path.split("?")[0] != "/api/ai/complete":
            return self.send_json(404, {"error": "Not found"})
        ok, why = configured()
        if not ok:
            return self.send_json(503, {"error": "AI is not configured: " + why})
        try:
            n = int(self.headers.get("content-length") or 0)
            if n > 40 * 1024 * 1024:
                return self.send_json(413, {"error": "Request too large"})
            req = json.loads(self.rfile.read(n).decode("utf-8"))
            out = call_model(req)
            return self.send_json(200, out)
        except Exception as e:  # noqa
            return self.send_json(502, {"error": str(e)})

def main():
    port = int(CFG["PORT"])
    ok, why = configured()
    srv = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print("=" * 64)
    print(f" PipingMentor AI - AI server v{VERSION}")
    print(f" Listening on http://0.0.0.0:{port}")
    print(f" Provider: {CFG.get('AI_PROVIDER')}   Model: {CFG.get('AI_MODEL') or '(not set)'}")
    print(" Status:   " + ("READY" if ok else "NOT CONFIGURED - " + why))
    print("=" * 64)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass

if __name__ == "__main__":
    main()
