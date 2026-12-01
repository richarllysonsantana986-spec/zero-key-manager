import os, secrets, hashlib, sqlite3
from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

ADMIN_PASSWORD=os.getenv("ADMIN_PASSWORD","")
SECRET_KEY=os.getenv("SECRET_KEY","")
if not ADMIN_PASSWORD or not SECRET_KEY:
    raise RuntimeError("Configure ADMIN_PASSWORD e SECRET_KEY nas variáveis de ambiente.")
DB=os.getenv("DATABASE_PATH","/var/data/keys.db" if os.path.isdir("/var/data") else "keys.db")
app=FastAPI(title="ZERO KEY MANAGER")
app.add_middleware(SessionMiddleware,secret_key=SECRET_KEY,https_only=True,same_site="lax")
app.mount("/static",StaticFiles(directory="app/static"),name="static")
templates=Jinja2Templates(directory="app/templates")
def conn():
    c=sqlite3.connect(DB,timeout=20); c.row_factory=sqlite3.Row; return c
def digest(k): return hashlib.sha256(k.encode()).hexdigest()
def now(): return datetime.now(timezone.utc)
with conn() as c:
    c.execute("""CREATE TABLE IF NOT EXISTS access_keys(id INTEGER PRIMARY KEY AUTOINCREMENT,key_hash TEXT UNIQUE NOT NULL,label TEXT NOT NULL,created_at TEXT NOT NULL,expires_at TEXT,revoked INTEGER NOT NULL DEFAULT 0)""")
def auth(req):
    if req.session.get("admin") is not True: raise HTTPException(401,"Não autorizado")
@app.get("/health")
def health(): return {"status":"ok"}
@app.get("/")
def dashboard(request:Request):
    if request.session.get("admin") is not True: return RedirectResponse("/login",303)
    with conn() as c: rows=c.execute("SELECT * FROM access_keys ORDER BY id DESC").fetchall()
    items=[]
    for r in rows:
        expired=bool(r["expires_at"] and datetime.fromisoformat(r["expires_at"])<=now())
        items.append({"id":r["id"],"label":r["label"],"created":r["created_at"][:16].replace("T"," "),"expires":r["expires_at"][:16].replace("T"," ") if r["expires_at"] else "Permanente","revoked":bool(r["revoked"]),"expired":expired})
    return templates.TemplateResponse("dashboard.html",{"request":request,"items":items,"active":sum(not x["revoked"] and not x["expired"] for x in items),"total":len(items),"new_key":request.session.pop("new_key",None)})
@app.get("/login")
def login_page(request:Request):
    return RedirectResponse("/",303) if request.session.get("admin") else templates.TemplateResponse("login.html",{"request":request,"error":None})
@app.post("/login")
def login(request:Request,password:str=Form(...)):
    if not secrets.compare_digest(password,ADMIN_PASSWORD):
        return templates.TemplateResponse("login.html",{"request":request,"error":"Senha incorreta."},status_code=401)
    request.session.clear(); request.session["admin"]=True
    return RedirectResponse("/",303)
@app.post("/logout")
def logout(request:Request):
    request.session.clear(); return RedirectResponse("/login",303)
@app.post("/keys")
def create(request:Request,label:str=Form(""),duration:str=Form(...)):
    auth(request); durations={"1h":timedelta(hours=1),"1d":timedelta(days=1),"30d":timedelta(days=30),"perm":None}
    if duration not in durations: raise HTTPException(400,"Duração inválida")
    raw="ZK-"+secrets.token_urlsafe(24); exp=(now()+durations[duration]).isoformat() if durations[duration] else None
    with conn() as c: c.execute("INSERT INTO access_keys(key_hash,label,created_at,expires_at) VALUES(?,?,?,?)",(digest(raw),(label.strip() or "Sem identificação")[:80],now().isoformat(),exp))
    request.session["new_key"]=raw; return RedirectResponse("/",303)
@app.post("/keys/{kid}/revoke")
def revoke(request:Request,kid:int):
    auth(request)
    with conn() as c: c.execute("UPDATE access_keys SET revoked=1 WHERE id=?",(kid,))
    return RedirectResponse("/",303)
@app.post("/keys/{kid}/delete")
def delete(request:Request,kid:int):
    auth(request)
    with conn() as c: c.execute("DELETE FROM access_keys WHERE id=?",(kid,))
    return RedirectResponse("/",303)
@app.post("/api/validate")
async def validate(request:Request):
    try: body=await request.json()
    except Exception: raise HTTPException(400,"JSON inválido")
    key=str(body.get("key","")).strip()
    if not key: return {"valid":False,"reason":"missing_key"}
    with conn() as c: r=c.execute("SELECT expires_at,revoked FROM access_keys WHERE key_hash=?",(digest(key),)).fetchone()
    if not r: return {"valid":False,"reason":"not_found"}
    if r["revoked"]: return {"valid":False,"reason":"revoked"}
    if r["expires_at"] and datetime.fromisoformat(r["expires_at"])<=now(): return {"valid":False,"reason":"expired"}
    return {"valid":True,"expires_at":r["expires_at"]}
