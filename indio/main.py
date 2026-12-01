import os, html, time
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
.dashboard{max-width:100%}.welcome{display:flex;justify-content:space-between;gap:12px;align-items:center}.eyebrow{font-size:10px;letter-spacing:2px;color:#fb6670;font-weight:800}.welcome h2{margin:5px 0}.live-dot{font-size:10px;color:#86efac;border:1px solid #285b3b;padding:7px 9px;border-radius:20px}.dashboard h3{font-size:14px;margin:22px 0 10px}.tiles{display:grid;grid-template-columns:1fr 1fr;gap:9px}.tile{background:#0d0e13;border:1px solid #34313a;border-radius:12px;padding:12px;min-width:0}.tile-icon{display:block;color:#ff5962;font-size:20px;margin-bottom:5px}.tile b,.tile strong,.tile small{display:block}.tile b{font-size:12px;color:#c4c4cc}.tile strong{font-size:13px;margin:5px 0;overflow-wrap:anywhere}.tile small{font-size:10px;color:#9696a0}.actions{display:grid;gap:9px}.actions button{margin:0}.secondary{background:#292a32;border:1px solid #51515c}.hint{font-size:12px}.notice{font-size:11px;line-height:1.5;color:#c4c4cc;background:#21191d;border-left:3px solid #c91f2b;padding:11px;border-radius:7px;margin:12px 0}.history{display:grid;gap:8px}.history-item{background:#0d0e13;border:1px solid #34313a;border-radius:10px;padding:10px}.history-item b,.history-item span,.history-item small{display:block}.history-item b{font-size:12px}.history-item span,.history-item small{font-size:11px;color:#a1a1aa;margin-top:3px}.fov-row{display:flex;justify-content:space-between;font-size:12px}.range{accent-color:#e52531;padding:0;margin:12px 0}.target-option.selected{background:#c91f2b;border-color:#ff5962}.fov-preview.esp-on{background:radial-gradient(circle,#29202a,#090a0e)}.fov-preview{height:150px;border-radius:12px;background:radial-gradient(circle,#22242c,#090a0e);display:grid;place-items:center;position:relative;overflow:hidden}.fov-preview span{position:absolute;bottom:9px;font-size:9px;letter-spacing:2px;color:#777}.fov-preview div{border:2px solid #ff3542;border-radius:50%;box-shadow:0 0 18px #f22a3b55;max-width:130px;max-height:130px}.logout{margin-top:18px;background:#292a32;border:1px solid #51515c}.panel{background:linear-gradient(155deg,#1c1b22 0%,#101116 70%);border:1px solid #5a303a;border-radius:24px;padding:25px;box-shadow:0 24px 70px #000b,0 0 35px #9d172522}.dashboard{max-width:100%}.welcome h2{font-size:27px;letter-spacing:1px}.tile,.game-launch,.inject-card{background:linear-gradient(145deg,#191a22,#0c0d12);border:1px solid #39323c;border-radius:16px;padding:16px;box-shadow:inset 0 1px #ffffff0a}.game-launch{margin:18px 0;border-color:#8c2633;background:linear-gradient(120deg,#35131b,#17151c 70%)}.game-launch b,.game-launch small{display:block}.game-launch b{font-size:21px;margin:5px 0}.game-launch small{color:#aaa}.game-launch button{margin-top:14px;background:linear-gradient(90deg,#ff3347,#a90f23);box-shadow:0 8px 22px #c91f2b55}.inject-card{margin:12px 0}.dashboard h3{letter-spacing:1.4px;color:#ff7780}.status{background:#191d20;border:1px solid #294c36}.target-option{font-size:11px;padding:11px 5px}.target-option.selected{background:linear-gradient(90deg,#e52b3b,#8d1423);border-color:#ff6974}.fov-preview{border:1px solid #44313a}.logout{width:100%}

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
        expiry = html.escape(str(request.session.get("expires","Permanente")))
        activated = str(request.session.get("activated_at", time.time()))
        activation_id = html.escape(str(request.session.get("activation_id", activated)))
        return page(f"""
<section class="panel dashboard">
  <div class="welcome"><div><span class="eyebrow">INDIO CHEAT • ACESSO AUTORIZADO</span><h2>REMOTE USE / ANDROID</h2><p class="muted">Bem-vindo, {label}</p></div><span class="live-dot">KEY ATIVA</span></div>
  <div class="status"><span class="ok">● SISTEMA AUTORIZADO</span><p>Validade: {expiry}</p></div>
  <div class="game-launch">
    <div><span class="eyebrow">PRONTO PARA JOGAR?</span><b>Free Fire</b><small>Abra o jogo instalado no seu Android.</small></div>
    <button type="button" id="open-game">ABRIR FREE FIRE</button>
    <p id="game-message" class="muted hint" aria-live="polite"></p>
  </div>
  <div class="inject-card">
    <b>Injetor</b>
    <p class="muted hint">Uma página web não consegue injetar arquivos ou modificar o Free Fire. Este painel não executa injeção.</p>
    <button type="button" class="secondary" id="inject-info">INJETAR</button>
    <p id="inject-message" class="hint" aria-live="polite"></p>
  </div>
  <h3>CONFIGURAÇÕES VISUAIS</h3>
  <div class="tile">
    <b>Área de referência</b>
    <div class="actions" style="grid-template-columns:repeat(3,1fr);margin-top:10px">
      <button type="button" class="secondary target-option" data-target="Peito">PEITO</button>
      <button type="button" class="secondary target-option" data-target="Pescoço">PESCOÇO</button>
      <button type="button" class="secondary target-option" data-target="Cabeça">CABEÇA</button>
    </div>
    <p id="target-selected" class="muted hint">Seleção visual: Peito</p>
  </div>
  <div class="tile" style="margin-top:10px">
    <b>ESP demonstrativo</b>
    <p class="muted hint">Efeito visual de demonstração dentro deste painel, sem leitura ou rastreamento de jogadores.</p>
    <button type="button" id="esp-toggle" class="secondary" aria-pressed="false">ATIVAR ESP DEMO</button>
  </div>
  <h3>FOV REGULÁVEL</h3>
  <div class="fov-row"><label for="fov-range">Campo visual</label><output id="fov-value">90°</output></div>
  <input id="fov-range" class="range" type="range" min="30" max="180" value="90">
  <div class="fov-preview" id="fov-preview"><div id="fov-circle"></div><span>PRÉVIA DO PAINEL</span></div>
  <p class="notice">Painel visual. Os controles não modificam jogos nem ativam funções externas.</p>
  <form method="post" action="/logout"><button class="logout" type="submit">SAIR</button></form>
</section>
<script>
(()=>{{
 const $=id=>document.getElementById(id);
 $("open-game").addEventListener("click",()=>{{
   $("game-message").textContent="Tentando abrir o Free Fire…";
   window.location.href="intent://#Intent;scheme=freefire;package=com.dts.freefireth;action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;end";
   setTimeout(()=>{{$("game-message").textContent="Se não abrir, verifique se o Free Fire está instalado. Para Free Fire MAX, abra pelo ícone do aplicativo."}},1800);
 }});
 $("inject-info").addEventListener("click",()=>{{
   $("inject-message").textContent="Injeção não disponível: o navegador não pode modificar ou injetar código no jogo.";
 }});
 document.querySelectorAll(".target-option").forEach(btn=>btn.addEventListener("click",()=>{{
   $("target-selected").textContent="Seleção visual: "+btn.dataset.target;
   document.querySelectorAll(".target-option").forEach(x=>x.classList.toggle("selected",x===btn));
 }}));
 const esp=$("esp-toggle");
 esp.addEventListener("click",()=>{{
   const on=esp.getAttribute("aria-pressed")!=="true";
   esp.setAttribute("aria-pressed",String(on));
   esp.textContent=on?"DESATIVAR ESP DEMO":"ATIVAR ESP DEMO";
   $("fov-preview").classList.toggle("esp-on",on);
   $("fov-circle").style.borderStyle=on?"dashed":"solid";
 }});
 const range=$("fov-range");
 const draw=()=>{{
   $("fov-value").textContent=range.value+"°";
   $("fov-circle").style.width=(40+Number(range.value)/180*120)+"px";
   $("fov-circle").style.height=(40+Number(range.value)/180*120)+"px";
 }};
 range.addEventListener("input",draw);draw();
}})();
</script>""")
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
    request.session["activated_at"] = time.time()
    request.session["activation_id"] = str(time.time_ns())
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
