"""Sign in to the Magnific MCP (OAuth 2.0 + PKCE) and hand Claude Code a fresh bearer token.

Why: the MCP server answers `initialize` without a login, so Claude Code shows it as connected and never
offers "Authenticate", but every tools/list call then fails with "Authentication required".

    .venv/Scripts/python -m cutaway.magnific_auth login     # once: opens the browser to sign in
    .venv/Scripts/python -m cutaway.magnific_auth headers   # used by .mcp.json headersHelper
    .venv/Scripts/python -m cutaway.magnific_auth status

Tokens live in ~/.cutaway/magnific_token.json, outside the repo. Never print them.
"""
import base64
import hashlib
import http.server
import json
import secrets
import sys
import threading
import time
import urllib.parse
import webbrowser
from pathlib import Path

import httpx

MCP_URL = "https://mcp.magnific.com"
REALM = "https://auth.magnific.com/realms/mcp/protocol/openid-connect"
REGISTER = "https://auth.magnific.com/realms/mcp/clients-registrations/openid-connect"
SCOPE = "openid profile email mcp:custom-audience"
PORT = 8765
REDIRECT = f"http://127.0.0.1:{PORT}/callback"
STORE = Path.home() / ".cutaway" / "magnific_token.json"


def _load():
    return json.loads(STORE.read_text()) if STORE.exists() else {}


def _save(d):
    STORE.parent.mkdir(parents=True, exist_ok=True)
    STORE.write_text(json.dumps(d, indent=2))


def _client_id(d):
    if d.get("client_id"):
        return d["client_id"]
    r = httpx.post(REGISTER, json={"client_name": "Cutaway (Claude Code)", "redirect_uris": [REDIRECT],
                                   "grant_types": ["authorization_code", "refresh_token"],
                                   "response_types": ["code"], "token_endpoint_auth_method": "none"}, timeout=30)
    if r.status_code >= 300:
        raise SystemExit(f"Client registration refused: HTTP {r.status_code}: {r.text[:400]}")
    d["client_id"] = r.json()["client_id"]
    _save(d)
    return d["client_id"]


def _keep(d, tok):
    d.update(access_token=tok["access_token"], expires_at=time.time() + int(tok.get("expires_in", 300)))
    if tok.get("refresh_token"):
        d["refresh_token"] = tok["refresh_token"]
        d["refresh_expires_at"] = time.time() + int(tok.get("refresh_expires_in") or 0) if tok.get(
            "refresh_expires_in") else None
    _save(d)


def login():
    d = _load()
    cid = _client_id(d)
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(16)
    got = {}

    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            got.update({k: v[0] for k, v in q.items()})
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(b"<h2>Magnific sign-in done. You can close this tab.</h2>")

        def log_message(self, *a):
            pass

    srv = http.server.HTTPServer(("127.0.0.1", PORT), H)
    threading.Thread(target=srv.handle_request, daemon=True).start()
    url = f"{REALM}/auth?" + urllib.parse.urlencode({
        "response_type": "code", "client_id": cid, "redirect_uri": REDIRECT, "scope": SCOPE, "state": state,
        "code_challenge": challenge, "code_challenge_method": "S256", "resource": MCP_URL})
    print("Opening the browser to sign in to Magnific. If it does not open, paste this link:\n" + url, flush=True)
    webbrowser.open(url)
    for _ in range(600):
        if got:
            break
        time.sleep(0.5)
    srv.server_close()
    if got.get("state") != state or "code" not in got:
        raise SystemExit(f"Sign-in failed or timed out: {got.get('error_description') or got.get('error') or 'no reply'}")
    r = httpx.post(f"{REALM}/token", data={"grant_type": "authorization_code", "code": got["code"],
                                          "redirect_uri": REDIRECT, "client_id": cid, "code_verifier": verifier,
                                          "resource": MCP_URL}, timeout=30)
    if r.status_code != 200:
        raise SystemExit(f"Token exchange failed: HTTP {r.status_code}: {r.text[:400]}")
    _keep(d, r.json())
    print("Signed in. Token saved to", STORE)


def _fresh():
    d = _load()
    if not d.get("access_token"):
        return None
    if d.get("expires_at", 0) - time.time() > 60:
        return d["access_token"]
    if not d.get("refresh_token"):
        return None
    r = httpx.post(f"{REALM}/token", data={"grant_type": "refresh_token", "refresh_token": d["refresh_token"],
                                          "client_id": d["client_id"], "resource": MCP_URL}, timeout=30)
    if r.status_code != 200:
        return None
    _keep(d, r.json())
    return d["access_token"]


def headers():
    tok = _fresh()
    if not tok:
        print("Magnific: not signed in; run `.venv/Scripts/python -m cutaway.magnific_auth login`", file=sys.stderr)
        print("{}")
        return
    print(json.dumps({"Authorization": f"Bearer {tok}"}))


def status():
    tok = _fresh()
    if not tok:
        print("Not signed in (or the session expired): run login.")
        return
    r = httpx.post(MCP_URL, headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json",
                                     "Accept": "application/json, text/event-stream"},
                   json={"jsonrpc": "2.0", "id": 1, "method": "initialize",
                         "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                    "clientInfo": {"name": "cutaway-check", "version": "1"}}}, timeout=30)
    print("Signed in; MCP initialize:", r.status_code)


if __name__ == "__main__":
    {"login": login, "headers": headers, "status": status}[sys.argv[1] if len(sys.argv) > 1 else "status"]()
