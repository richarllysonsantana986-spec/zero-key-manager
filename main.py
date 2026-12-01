import os, sqlite3, secrets, hashlib
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from starlette.middleware.sessions import SessionMiddleware
from contextlib import closing

APP_NAME = "ZERO | Key Manager"
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "")
SECRET_KEY = os.getenv("SECRET_KEY", "")
DB_PATH = os.getenv("DB_PATH", "/tmp/zero_keys.db")
if not ADMIN_PASSWORD or not SECRET_KEY:
    print("WARNING: Configure ADMIN_PASSWORD and SECRET_KEY in the hosting environment.")

app = FastAPI()
app.add_middleware(SessionMiddleware, secret_key=SECRET_KEY or "unsafe-dev-key-change-me", https_only=True, same_site="lax")

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE IF NOT EXISTS keys (
        id INTEGER PRIMARY KEY AUTOINCREMENT, token_hash TEXT UNIQUE NOT NULL,
        label TEXT NOT NULL, duration TEXT NOT NULL, created_at TEXT NOT NULL,
        expires_at TEXT, revoked INTEGER NOT NULL DEFAULT 0)""")
    conn.commit()
    return conn

def digest(value): return hashlib.sha256(value.encode()).hexdigest()
def now(): return datetime.now(timezone.utc)
def fmt(value):
    if not value: return "Permanente"
    return datetime.fromisoformat(value).astimezone().strftime("%d/%m/%Y %H:%M")
def page(body):
    return HTMLResponse("""<!doctype html><html lang="pt-br"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>ZERO Key Manager</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#090d16;color:#eef2ff;font:15px system-ui;min-height:100vh}
main{max-width:980px;margin:36px auto;padding:18px}.top{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:24px}
h1{font-size:25px;letter-spacing:3px;margin:0}.muted{color:#98a4bd}.panel{background:#111827;border:1px solid #263247;border-radius:16px;padding:20px;margin:14px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}input,select,button{width:100%;padding:13px;border-radius:10px;border:1px solid #334155;background:#0b1220;color:#fff;font:inherit}
button,.btn{background:#7657ff;border:0;font-weight:700;cursor:pointer;text-decoration:none;text-align:center;display:inline-block;padding:12px 16px;border-radius:10px;color:white}
.row{display:flex;gap:10px;align-items:center}.row>*{width:auto}table{width:100%;border-collapse:collapse}td,th{text-align:left;padding:12px 8px;border-bottom:1px solid #263247}th{color:#9eacc5;font-size:12px}
.token{font-family:monospace;overflow-wrap:anywhere;color:#b6a8ff}.danger{background:#b9384c}.success{color:#6ee7a0}.error{color:#ff9ca8}
@media(max-width:600px){main{margin:12px auto;padding:12px}.panel{padding:14px}.tablewrap{overflow:auto}td,th{white-space:nowrap}}
</style><main>""" + body + "</main></html>")
def require_admin(request):
    if not request.session.get("admin"): raise HTTPException(401, "Faça login")
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    if not request.session.get("admin"):
        return page('<section class="panel" style="max-width:420px;margin:10vh auto"><h1>ZERO</h1><p class="muted">Painel privado de gerenciamento de Keys</p><form method="post" action="/login"><input name="password" type="password" placeholder="Senha administrativa" required><br><br><button>Entrar</button></form></section>')
    with closing(db()) as c: rows=c.execute("SELECT * FROM keys ORDER BY id DESC LIMIT 100").fetchall()
    body='<div class="top"><div><h1>ZERO</h1><div class="muted">KEY MANAGER / PAINEL ADMINISTRATIVO</div></div><a class="btn danger" href="/logout">Sair</a></div>'
    body+='<section class="panel"><h2>Gerar nova Key</h2><form method="post" action="/generate"><div class="grid"><input name="label" placeholder="Nome / cliente (opcional)" maxlength="80"><select name="duration"><option value="1h">1 hora</option><option value="1d">1 dia</option><option value="30d">1 mês (30 dias)</option><option value="perm">Permanente</option></select><button>GERAR KEY</button></div></form></section>'
    body+='<section class="panel"><h2>Keys geradas</h2><div class="tablewrap"><table><tr><th>Cliente</th><th>Tipo</th><th>Expira</th><th>Status</th><th>Ação</th></tr>'
    for r in rows:
        expired = bool(r["expires_at"] and datetime.fromisoformat(r["expires_at"]) <= now())
        status = "Revogada" if r["revoked"] else ("Expirada" if expired else "Ativa")
        action = "" if r["revoked"] or expired else f'<form method="post" action="/revoke/{r["id"]}"><button class="danger">Revogar</button></form>'
        body+=f'<tr><td>{html_escape(r["label"])}</td><td>{r["duration"]}</td><td>{fmt(r["expires_at"])}</td><td>{status}</td><td>{action}</td></tr>'
    body+='</table></div></section><p class="muted">A chave completa é exibida somente no momento da criação. Guarde-a antes de sair desta tela.</p>'
    return page(body)
def html_escape(s):
    return str(s).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace('"',"&quot;").replace("'","&#x27;")
@app.post("/login")
def login(request: Request, password: str=Form(...)):
    if not ADMIN_PASSWORD or not secrets.compare_digest(password, ADMIN_PASSWORD):
        return page('<section class="panel"><p class="error">Senha incorreta ou senha administrativa não configurada.</p><a href="/">Voltar</a></section>')
    request.session["admin"]=True
    return RedirectResponse("/",status_code=303)
@app.get("/logout")
def logout(request: Request):
    request.session.clear(); return RedirectResponse("/",status_code=303)
@app.post("/generate", response_class=HTMLResponse)
def generate(request: Request, label: str=Form(""), duration: str=Form(...)):
    require_admin(request)
    durations={"1h":timedelta(hours=1),"1d":timedelta(days=1),"30d":timedelta(days=30),"perm":None}
    if duration not in durations: raise HTTPException(400,"Duração inválida")
    token="ZERO-"+secrets.token_urlsafe(24)
    expiry=now()+durations[duration] if durations[duration] else None
    with closing(db()) as c:
        c.execute("INSERT INTO keys(token_hash,label,duration,created_at,expires_at) VALUES(?,?,?,?,?)",(digest(token),label.strip()[:80] or "Sem identificação",duration,now().isoformat(),expiry.isoformat() if expiry else None)); c.commit()
    return page(f'<section class="panel"><h2 class="success">Key criada!</h2><p>Copie e envie esta chave. Ela não será exibida novamente.</p><p class="token">{token}</p><button onclick="navigator.clipboard.writeText(\'{token}\')">Copiar Key</button><p><a class="btn" href="/">Voltar ao painel</a></p></section>')
@app.post("/revoke/{key_id}")
def revoke(request: Request,key_id:int):
    require_admin(request)
    with closing(db()) as c: c.execute("UPDATE keys SET revoked=1 WHERE id=?",(key_id,)); c.commit()
    return RedirectResponse("/",status_code=303)
@app.post("/api/validate")
async def validate(request: Request):
    data=await request.json()
    token=str(data.get("key","")).strip()
    if not token: return JSONResponse({"valid":False,"reason":"missing_key"},status_code=400)
    with closing(db()) as c: row=c.execute("SELECT * FROM keys WHERE token_hash=?",(digest(token),)).fetchone()
    if not row: return {"valid":False,"reason":"not_found"}
    if row["revoked"]: return {"valid":False,"reason":"revoked"}
    if row["expires_at"] and datetime.fromisoformat(row["expires_at"]) <= now(): return {"valid":False,"reason":"expired"}
    return {"valid":True,"label":row["label"],"expires_at":row["expires_at"]}
