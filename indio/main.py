import os, html
import httpx
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from starlette.middleware.sessions import SessionMiddleware

API_URL = os.getenv("KEY_API_URL", "https://zero-key-manager.onrender.com/api/validate")
SESSION_SECRET = os.getenv("SESSION_SECRET", "")
if not SESSION_SECRET:
    raise RuntimeError("Configure SESSION_SECRET no Render")

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=SESSION_SECRET, https_only=True, same_site="lax")

def page(content):
    return HTMLResponse("""<!doctype html><html lang="pt-br"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>INDIO CHEAT</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#08090d;color:#f4f4f5;font:16px system-ui;min-height:100vh;display:grid;place-items:center;padding:20px}
main{width:min(100%,440px)}.brand{text-align:center;margin-bottom:22px}.logo{width:min(100%,330px);height:auto;filter:drop-shadow(0 8px 20px #b51225aa)}.brand p{color:#9ca3af;letter-spacing:3px;font-size:11px}
.panel{background:#14151b;border:1px solid #38313a;border-radius:18px;padding:24px;box-shadow:0 18px 60px #0009}h2{margin-top:0}input,button{width:100%;padding:14px;border-radius:10px;font:inherit}input{background:#090a0e;border:1px solid #45404a;color:white;margin:10px 0 14px}button{background:#c91f2b;border:0;color:white;font-weight:800;cursor:pointer}small,.muted{color:#a1a1aa}.status{padding:12px;border-radius:10px;background:#20232b;margin:14px 0}.ok{color:#86efac}.bad{color:#fca5a5}a{color:#f87171}.foot{text-align:center;color:#71717a;font-size:12px;margin-top:18px}
</style><main><header class="brand">
<svg class="logo" viewBox="0 0 360 220" role="img" aria-label="Logo INDIO CHEAT" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="r" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ff5962"/><stop offset=".55" stop-color="#e51f2b"/><stop offset="1" stop-color="#760b16"/></linearGradient><linearGradient id="s" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#777"/></linearGradient></defs>
<path d="M180 8 218 28 252 25 242 58 270 83 243 104 250 137 214 132 180 157 146 132 110 137 117 104 90 83 118 58 108 25 142 28Z" fill="#15151a" stroke="url(#r)" stroke-width="7"/>
<path d="M180 25 202 49 226 43 216 72 235 88 211 101 207 126 180 111 153 126 149 101 125 88 144 72 134 43 158 49Z" fill="#25252b" stroke="url(#s)" stroke-width="3"/>
<path d="M146 79 174 88 180 105 186 88 214 79 204 101 180 119 156 101Z" fill="url(#r)"/>
<path d="M153 67 174 73 180 85 186 73 207 67 197 84 180 91 163 84Z" fill="#e8e8e8"/>
<path d="M80 151 280 151 260 177 100 177Z" fill="url(#r)"/>
<text x="180" y="197" text-anchor="middle" font-family="Arial Black,Arial,sans-serif" font-size="31" font-weight="900" letter-spacing="3" fill="url(#s)" stroke="#171717" stroke-width="1">INDIO CHEAT</text>
</svg>
<p>PAINEL DE ACESSO</p></header>""" + content + """<div class="foot">Acesso protegido por Key • INDIO CHEAT</div></main></html>""")

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    if request.session.get("authorized"):
        label = html.escape(str(request.session.get("label","Usuário")))
        expiry = html.escape(str(request.session.get("expires","")))
        return page(f'<section class="panel"><h2>Bem-vindo</h2><div class="status"><span class="ok">● Key validada</span><p>Conta: {label}</p><p>Validade: {expiry or "Permanente"}</p></div><p class="muted">Painel web de acesso. Este site não injeta código nem modifica jogos.</p><form method="post" action="/logout"><button>Sair</button></form></section>')
    return page('<section class="panel"><h2>Entrar com Key</h2><p class="muted">Digite a chave recebida do administrador.</p><form method="post" action="/login"><input name="key" placeholder="Cole sua Key aqui" autocomplete="off" required><button>VALIDAR ACESSO</button></form></section>')

@app.post("/login", response_class=HTMLResponse)
async def login(request: Request, key: str = Form(...)):
    key = key.strip()
    if not key or len(key) > 200:
        return page('<section class="panel"><p class="bad">Key inválida.</p><a href="/">Tentar novamente</a></section>')
    try:
        async with httpx.AsyncClient(timeout=12) as client:
            response = await client.post(API_URL, json={"key": key})
            data = response.json()
    except Exception:
        return page('<section class="panel"><p class="bad">Não foi possível consultar o servidor de Keys. Tente novamente.</p><a href="/">Voltar</a></section>')
    if response.status_code != 200 or not data.get("valid"):
        return page('<section class="panel"><p class="bad">Key inválida, expirada ou revogada.</p><a href="/">Tentar novamente</a></section>')
    request.session.clear()
    request.session["authorized"] = True
    request.session["label"] = str(data.get("label") or "Usuário")[:80]
    request.session["expires"] = str(data.get("expires_at") or "Permanente")[:50]
    return RedirectResponse("/", status_code=303)

@app.post("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/", status_code=303)

@app.get("/health")
async def health():
    return {"ok": True, "app": "INDIO CHEAT"}
