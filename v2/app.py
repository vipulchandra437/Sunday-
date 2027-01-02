"""Vercel deployment probe, intentionally not the developer or live smoke API.

No credentials, inference, database, task execution, or disk state are required.
A successful deployment of this probe proves hosting only, not AI readiness.
"""
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

_HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": (
        "default-src 'none'; style-src 'unsafe-inline'; "
        "base-uri 'none'; frame-ancestors 'none'; form-action 'none'"
    ),
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "X-Frame-Options": "DENY",
}


@app.middleware("http")
async def no_cache(request, call_next):
    response = await call_next(request)
    response.headers.update(_HEADERS)
    return response


@app.get("/", response_class=HTMLResponse)
def index():
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SUNDAY V2 — Deployment check</title>
<style>
:root{color-scheme:dark;background:#101722;color:#eef4ff;font:16px system-ui,sans-serif}
*{box-sizing:border-box}body{margin:0;padding:24px}
main{max-width:560px;margin:8vh auto;background:#172230;border:1px solid #334455;
border-radius:16px;padding:clamp(20px,5vw,36px)}
header{font-size:14px;color:#68e0c6;letter-spacing:.14em;font-weight:700}
h1{font-size:clamp(24px,5vw,36px);line-height:1.2;margin:28px 0 12px}
p{line-height:1.6;color:#b3c3d4}dl{margin:24px 0}
dt{font-size:14px;color:#b3c3d4;margin-top:14px}dd{margin:4px 0;font-weight:600}
a{color:#68e0c6}a:focus-visible{outline:2px solid #68e0c6;outline-offset:4px}
</style></head><body><main>
<header>SUNDAY V2</header><h1>Deployment check</h1>
<p>The FastAPI hosting probe is responding. This is not the AI assistant yet.</p>
<dl><dt>Backend hosting</dt><dd>Responding</dd>
<dt>Cloud AI and database</dt><dd>Not activated</dd>
<dt>Computer control</dt><dd>Disabled</dd></dl>
<a href="/health">View backend health</a>
</main></body></html>"""


@app.get("/health")
def health():
    return {
        "mode": "deployment-check-only",
        "backend": "responding",
        "cloud_ai_enabled": False,
        "database_connected": False,
        "device_connected": False,
        "live_account_verified": False,
    }
