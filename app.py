import os
import re
import io
import base64
import requests
import streamlit as st
from PIL import Image
import streamlit.components.v1 as components

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

st.set_page_config(page_title="BoardLab AI — Interactive STEM Observatory", page_icon="🔬", layout="wide")

st.markdown("""
<style>
.hero {
    background: radial-gradient(circle at 12% 20%, #0ea5e933, transparent 42%),
                radial-gradient(circle at 88% 80%, #8b5cf633, transparent 42%),
                linear-gradient(135deg, #050a15 0%, #0f172a 55%, #0b2447 100%);
    padding: 22px 26px;
    border-radius: 18px;
    border: 1px solid #38bdf855;
    box-shadow: 0 0 36px #38bdf822;
    margin-bottom: 16px;
}
.hero h1 { margin: 0; font-size: 2rem; color: #f8fafc; letter-spacing: -0.5px; }
.hero p { margin: 6px 0 0 0; color: #94a3b8; font-size: 1rem; }
.badge-row { margin-top: 12px; display: flex; gap: 8px; flex-wrap: wrap; }
.badge {
    background: #38bdf822; color: #38bdf8; border: 1px solid #38bdf866;
    padding: 4px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 600;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🔬 BoardLab AI — Interactive STEM Observatory</h1>
  <p>Upload any textbook diagram → AI identifies & grounds it → builds a cinematic teaching simulator with Free-Body Vectors, Microscopic X-Ray view, self-drawing Chalkboard math, Auto-Sweep experiment & synchronized Urdu/English narration.</p>
  <div class="badge-row">
    <span class="badge">⚡ Gemini Multimodal</span>
    <span class="badge">🔬 Macro + Micro X-Ray</span>
    <span class="badge">➗ Live Formula Derivation</span>
    <span class="badge">🎬 Clamped Canvas Guided Tour</span>
    <span class="badge">🔊 Bilingual Voice Professor</span>
    <span class="badge">📈 Auto-Sweep Trace</span>
    <span class="badge">🇵🇰 FBISE Aligned</span>
  </div>
</div>
""", unsafe_allow_html=True)

api_key = os.environ.get("GEMINI_API_KEY", "").strip()
if not api_key:
    try:
        api_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
    except Exception:
        api_key = ""
api_ready = bool(api_key and not api_key.startswith("put_"))

if not api_ready:
    st.info("💡 Running without GEMINI_API_KEY — Instant Observatory Demo & Fallback work 100% offline.")

MODEL_CANDIDATES = [
    "gemini-3-flash-preview",
    "gemini-2.5-flash",
    "gemini-flash-latest",
    "gemini-2.0-flash",
]

def _img_part(pil_image: Image.Image):
    buf = io.BytesIO()
    pil_image.save(buf, format="PNG")
    return {
        "inline_data": {
            "mime_type": "image/png",
            "data": base64.b64encode(buf.getvalue()).decode("utf-8"),
        }
    }

def gen_text(prompt: str, pil_image=None, timeout=55) -> str:
    if not api_ready:
        raise RuntimeError("No GEMINI_API_KEY configured")
    parts = [{"text": prompt}]
    if pil_image is not None:
        parts.append(_img_part(pil_image))

    errors = []
    for model in MODEL_CANDIDATES:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        try:
            r = requests.post(url, json={"contents": [{"parts": parts}]}, timeout=timeout)
            if r.status_code != 200:
                errors.append(f"{model}: HTTP {r.status_code}")
                continue
            data = r.json()
            cands = data.get("candidates") or []
            if not cands:
                errors.append(f"{model}: no candidates")
                continue
            out_parts = cands[0].get("content", {}).get("parts", [])
            texts = [p.get("text", "") for p in out_parts if p.get("text")]
            if texts:
                return "\n".join(texts)
        except Exception as e:
            errors.append(f"{model}: {type(e).__name__}")
    raise RuntimeError(" | ".join(errors[-2:]))

def wiki_summary(query: str) -> str:
    try:
        r = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={"action": "query", "list": "search", "srsearch": query, "format": "json", "utf8": 1, "srlimit": 1},
            timeout=8,
        ).json()
        hits = r.get("query", {}).get("search", [])
        if not hits:
            return "No external summary found."
        title = hits[0]["title"]
        s = requests.get(
            f"https://en.wikipedia.org/api/rest_v1/page/summary/{requests.utils.quote(title)}",
            timeout=8,
        ).json()
        return f"Reference: {title}\n{s.get('extract', '')[:700]}"
    except Exception:
        return "Wikipedia grounding unavailable."

def clean_html(raw: str) -> str:
    raw = raw.strip()
    raw = re.sub(r"^```(?:html)?\s*", "", raw, flags=re.IGNORECASE)
    raw = re.sub(r"\s*```$", "", raw)
    return raw.strip()

# ==============================================================================
# OBSERVATORY DEMO HTML (Macro + Micro X-Ray + Chalkboard + Safe Canvas Tour)
# ==============================================================================
OBSERVATORY_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<style>
  :root{
    --bg:#040812; --panel:#0b1426; --border:#1e3a5f; --cyan:#38bdf8;
    --amber:#fbbf24; --green:#22c55e; --pink:#f472b6; --purple:#a78bfa;
  }
  *{box-sizing:border-box;}
  body{
    margin:0; padding:12px; font-family:'Segoe UI',system-ui,sans-serif;
    background:radial-gradient(circle at 15% 10%,#0c4a6e33,transparent 40%),
               radial-gradient(circle at 85% 90%,#4c1d9533,transparent 40%),
               var(--bg);
    color:#e2e8f0;
  }
  .wrap{max-width:1140px; margin:auto; position:relative; z-index:1;}
  .topbar{display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:10px;}
  .title{font-size:1.3rem; font-weight:800; background:linear-gradient(90deg,#38bdf8,#a78bfa,#f472b6);
         -webkit-background-clip:text; background-clip:text; color:transparent;}
  .mode-pill{
    background:#0f1c36; border:1px solid #38bdf866; color:#38bdf8;
    padding:5px 12px; border-radius:999px; font-size:0.78rem; font-weight:700;
  }
  .grid{display:grid; grid-template-columns:1.55fr 1fr; gap:14px;}
  @media(max-width:860px){.grid{grid-template-columns:1fr;}}
  .card{
    background:rgba(11,20,38,0.86); backdrop-filter:blur(8px);
    border:1px solid var(--border); border-radius:16px; padding:14px;
    box-shadow:0 10px 32px #00000077;
  }
  .tour-bar{
    display:flex; justify-content:space-between; align-items:center; gap:10px;
    background:#0a1a33; border:1px solid #38bdf855; border-radius:12px;
    padding:8px 12px; margin-bottom:10px;
  }
  .tour-info{font-size:0.86rem; line-height:1.4;}
  .tour-info b{color:var(--amber);}
  .stage-wrap{position:relative; border-radius:14px; overflow:hidden; background:#050c1a; border:1px solid #1e3a5f;}
  canvas#mainCanvas{width:100%; height:430px; display:block; cursor:grab;}
  canvas#mainCanvas:active{cursor:grabbing;}
  .controls{display:grid; grid-template-columns:1fr 1fr 1fr; gap:10px; margin-top:12px;}
  @media(max-width:700px){.controls{grid-template-columns:1fr;}}
  .ctl{background:#081124; border:1px solid #1e293b; border-radius:10px; padding:8px 10px;}
  .ctl label{font-size:0.75rem; color:#94a3b8; display:flex; justify-content:space-between;}
  .ctl b{color:#fff; font-size:0.84rem;}
  input[type=range]{width:100%; accent-color:var(--cyan); margin-top:5px;}
  .row{display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-top:10px;}
  .btn{
    border:none; border-radius:10px; padding:8px 13px; font-weight:700;
    font-size:0.82rem; cursor:pointer; transition:transform 0.12s;
  }
  .btn:active{transform:scale(0.96);}
  .btn-cyan{background:linear-gradient(135deg,#38bdf8,#0ea5e9); color:#04101f;}
  .btn-amber{background:linear-gradient(135deg,#fbbf24,#f59e0b); color:#1a1202;}
  .btn-purple{background:linear-gradient(135deg,#a78bfa,#8b5cf6); color:#0b061a;}
  .btn-outline{background:#0f1b33; color:#93c5fd; border:1px solid #38bdf866;}
  .stats{display:grid; grid-template-columns:1fr 1fr; gap:8px;}
  .stat{background:#081124; border:1px solid #1e293b; border-radius:10px; padding:9px 10px;}
  .stat span{font-size:0.72rem; color:#94a3b8; display:block;}
  .stat b{font-size:1.04rem; color:#fff;}
  .chalkboard{
    margin-top:12px; background:#061324; border:1px solid #1e3a5f;
    border-radius:12px; padding:12px; font-family:'Cambria Math', Georgia, serif;
  }
  .chalkboard .step{font-size:0.92rem; margin:5px 0; color:#cbd5e1;}
  .chalkboard .hl-c{color:#38bdf8; font-weight:700;}
  .chalkboard .hl-a{color:#fbbf24; font-weight:700;}
  .chalkboard .hl-g{color:#22c55e; font-weight:700;}
  .bilingual{display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-top:12px;}
  @media(max-width:720px){.bilingual{grid-template-columns:1fr;}}
  .rtl{direction:rtl; text-align:right; unicode-bidi:plaintext; line-height:1.75;}
  .quiz-btn{
    display:block; width:100%; text-align:left; margin:5px 0; padding:8px 12px;
    border-radius:8px; border:1px solid #334155; background:#09152a; color:#e2e8f0;
    cursor:pointer; font-size:0.84rem;
  }
  .quiz-btn.correct{background:#14532d; border-color:#22c55e;}
  .quiz-btn.wrong{background:#7f1d1d; border-color:#ef4444;}
  #confettiCanvas{
    position:fixed; inset:0; width:100%; height:100%; pointer-events:none;
    z-index:999; background:transparent !important;
  }
  .toast{
    position:fixed; top:12px; left:50%; transform:translateX(-50%);
    background:#0f172a; border:1px solid var(--cyan); color:#fff;
    padding:7px 15px; border-radius:999px; font-size:0.82rem; font-weight:600;
    z-index:1000; opacity:0; transition:opacity 0.25s; pointer-events:none;
  }
  .toast.show{opacity:1;}
</style>
</head>
<body>
<div class="toast" id="toast">Observatory Ready</div>
<div class="wrap">
  <div class="topbar">
    <div class="title">🔬 Lever & Torque Observatory — Macro + Micro X-Ray</div>
    <div class="mode-pill">Interactive Teaching Lab</div>
  </div>

  <div class="grid">
    <!-- LEFT: Canvas Observatory + Safe Tour Bar -->
    <div class="card">
      <div class="tour-bar" id="tourBar">
        <div class="tour-info" id="tourInfo">
          <b>Guided Tour:</b> Click <b>Start Guided Tour</b> to inspect the Load, Fulcrum, Force Vectors, and Micro Stress X-Ray step by step.
        </div>
        <div style="display:flex; gap:6px;">
          <button class="btn btn-amber" id="tourStartBtn">🎬 Start Guided Tour</button>
          <button class="btn btn-cyan" id="tourNextBtn" style="display:none;">Next ▶</button>
          <button class="btn btn-outline" id="tourCloseBtn" style="display:none;">✕</button>
        </div>
      </div>

      <div class="stage-wrap">
        <canvas id="mainCanvas"></canvas>
      </div>

      <div class="controls">
        <div class="ctl">
          <label>Fulcrum Position (X) <b id="fVal">310</b></label>
          <input type="range" id="fulcrumRange" min="150" max="470" value="310"/>
        </div>
        <div class="ctl">
          <label>Load Mass (kg) <b id="mVal">50</b></label>
          <input type="range" id="massRange" min="10" max="100" value="50"/>
        </div>
        <div class="ctl">
          <label>Applied Effort (N) <b id="aVal">250</b></label>
          <input type="range" id="effortRange" min="10" max="900" value="250" step="5"/>
        </div>
      </div>

      <div class="row">
        <button class="btn btn-purple" id="sweepBtn">📈 Auto-Sweep Experiment</button>
        <button class="btn btn-cyan" id="speakBtn">🔊 Urdu Professor</button>
        <button class="btn btn-outline" id="resetBtn">↺ Reset</button>
      </div>
    </div>

    <!-- RIGHT: Telemetry + Live Chalkboard Derivation -->
    <div class="card">
      <div class="stats">
        <div class="stat"><span>Mechanical Advantage</span><b id="maOut">1.00</b></div>
        <div class="stat"><span>Required Effort</span><b id="reqOut">490 N</b></div>
        <div class="stat"><span>Load Force (mg)</span><b id="loadOut">490 N</b></div>
        <div class="stat"><span>Fulcrum Reaction</span><b id="reactOut">740 N</b></div>
      </div>

      <div class="chalkboard">
        <div style="font-size:0.78rem; color:#38bdf8; font-weight:700; margin-bottom:4px;">
          ➗ LIVE CHALKBOARD DERIVATION
        </div>
        <div class="step" id="eq1"></div>
        <div class="step" id="eq2"></div>
        <div class="step" id="eq3"></div>
      </div>

      <div style="margin-top:10px;">
        <canvas id="graphCanvas" width="420" height="112" style="width:100%; border-radius:10px; background:#050c1a; display:block;"></canvas>
        <div style="font-size:0.72rem; color:#94a3b8; margin-top:3px;">
          Cyan: Required Effort vs Fulcrum • Green dashed: Applied Effort • Yellow dot: Current • Pink: Auto-Sweep Ghost Trace
        </div>
      </div>
    </div>
  </div>

  <div class="card" style="margin-top:14px;">
    <div class="bilingual">
      <div>
        <h4 style="margin:0 0 6px 0; color:#38bdf8;">Professor Notes — English</h4>
        <p id="engText" style="margin:0; font-size:0.88rem; line-height:1.55;"></p>
      </div>
      <div class="rtl">
        <h4 style="margin:0 0 6px 0; color:#38bdf8; text-align:right;">پروفیسر نوٹس — اردو</h4>
        <p id="urduText" style="margin:0; font-size:0.9rem;"></p>
      </div>
    </div>
  </div>

  <div class="card" style="margin-top:14px;">
    <h4 style="margin:0 0 8px 0;">🧠 Concept Mastery Check</h4>
    <div id="mcqBox"></div>
  </div>

  <div style="margin-top:10px; font-size:0.75rem; color:#64748b; text-align:center;">
    Grounded with Wikipedia • Sample Educational Prototype — BoardLab AI
  </div>
</div>

<canvas id="confettiCanvas"></canvas>

<script>
// RoundRect polyfill safety
if(!CanvasRenderingContext2D.prototype.roundRect){
  CanvasRenderingContext2D.prototype.roundRect = function(x,y,w,h,r){
    if(w<2*r) r=w/2; if(h<2*r) r=h/2;
    this.beginPath(); this.moveTo(x+r,y);
    this.arcTo(x+w,y,x+w,y+h,r); this.arcTo(x+w,y+h,x,y+h,r);
    this.arcTo(x,y+h,x,y,r); this.arcTo(x,y,x+w,y,r);
    this.closePath(); return this;
  };
}

// Web Audio Synth
let audioCtx = null;
function beep(freq=440, dur=0.06, type='sine', vol=0.05){
  try{
    if(!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    const osc = audioCtx.createOscillator(), gain = audioCtx.createGain();
    osc.type = type; osc.frequency.value = freq;
    gain.gain.setValueAtTime(vol, audioCtx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + dur);
    osc.connect(gain); gain.connect(audioCtx.destination);
    osc.start(); osc.stop(audioCtx.currentTime + dur);
  }catch(e){}
}

const state = {
  fulcrumX: 310, loadMass: 50, appliedEffort: 250, g: 9.8,
  liftAngle: 0, xrayPhase: 0, sweepActive: false, sweepDir: 1,
  ghostTrace: [], dragging: false, tourStep: -1
};

const canvas = document.getElementById('mainCanvas');
const ctx = canvas.getContext('2d');

function fitCanvas(){
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  canvas.width = Math.max(420, rect.width) * dpr;
  canvas.height = 430 * dpr;
  ctx.setTransform(dpr,0,0,dpr,0,0);
}
window.addEventListener('resize', fitCanvas);

const LOAD_X = 115;
const EFF_X = 520;
const BEAM_Y = 230;

function computePhysics(){
  const pivot = state.fulcrumX;
  const loadArm = Math.max(25, pivot - LOAD_X);
  const effortArm = Math.max(25, EFF_X - pivot);
  const loadForce = state.loadMass * state.g;
  const ma = effortArm / loadArm;
  const requiredEffort = loadForce / ma;
  const lifted = state.appliedEffort >= requiredEffort;
  const fulcrumReaction = lifted ? (loadForce + state.appliedEffort) : loadForce;
  return {pivot, loadArm, effortArm, loadForce, ma, requiredEffort, lifted, fulcrumReaction};
}

// ==================== DRAW MACRO + MICRO X-RAY ====================
function drawObservatory(){
  const w = canvas.clientWidth, h = 430;
  ctx.clearRect(0,0,w,h);

  // Scale world x [0..620] to canvas
  const padX = 24;
  const scale = (w - padX*2) / 620;
  const mx = x => padX + x * scale;
  const my = y => y * (h / 430);

  // Background grid
  ctx.strokeStyle = '#0d203a'; ctx.lineWidth = 1;
  for(let x=0; x<w; x+=34){ ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x,h); ctx.stroke(); }
  for(let y=0; y<h; y+=34){ ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(w,y); ctx.stroke(); }

  const p = computePhysics();

  // Floor line
  ctx.strokeStyle = '#1e3a5f'; ctx.lineWidth = 3;
  ctx.beginPath(); ctx.moveTo(mx(30), my(285)); ctx.lineTo(mx(590), my(285)); ctx.stroke();

  // Fulcrum glow + triangle
  const fx = mx(p.pivot);
  const fy = my(235);
  const gradF = ctx.createRadialGradient(fx, fy, 4, fx, fy, 70);
  gradF.addColorStop(0, '#fbbf2455'); gradF.addColorStop(1, 'transparent');
  ctx.fillStyle = gradF; ctx.beginPath(); ctx.arc(fx, fy, 70, 0, Math.PI*2); ctx.fill();

  ctx.beginPath();
  ctx.moveTo(fx, my(218));
  ctx.lineTo(fx - 32*scale, my(284));
  ctx.lineTo(fx + 32*scale, my(284));
  ctx.closePath();
  ctx.fillStyle = '#fbbf24'; ctx.fill();
  ctx.strokeStyle = '#fef08a'; ctx.lineWidth = 2; ctx.stroke();

  // Lever group rotation
  const targetAngle = p.lifted ? -6.5 : 0;
  state.liftAngle += (targetAngle - state.liftAngle) * 0.14;

  ctx.save();
  ctx.translate(fx, my(BEAM_Y - 22));
  ctx.rotate(state.liftAngle * Math.PI / 180);
  ctx.translate(-fx, -my(BEAM_Y - 22));

  // Beam with stress heatmap color
  const stressRatio = Math.min(1, p.requiredEffort / 900);
  const beamGrad = ctx.createLinearGradient(mx(65), 0, mx(550), 0);
  beamGrad.addColorStop(0, '#38bdf8');
  beamGrad.addColorStop(0.5, stressRatio > 0.65 ? '#f59e0b' : '#818cf8');
  beamGrad.addColorStop(1, '#a78bfa');

  ctx.fillStyle = beamGrad;
  ctx.shadowColor = '#38bdf8'; ctx.shadowBlur = 14;
  ctx.beginPath(); ctx.roundRect(mx(65), my(BEAM_Y - 8), 490*scale, 16*scale, 8); ctx.fill();
  ctx.shadowBlur = 0;

  // Load block
  const lx = mx(LOAD_X);
  ctx.fillStyle = p.lifted ? '#22c55e' : '#38bdf8';
  ctx.shadowColor = p.lifted ? '#22c55e' : '#38bdf8'; ctx.shadowBlur = 16;
  ctx.beginPath(); ctx.roundRect(lx - 28*scale, my(165), 56*scale, 62*scale, 8); ctx.fill();
  ctx.shadowBlur = 0;
  ctx.fillStyle = '#04101f'; ctx.font = `800 ${Math.max(11, 12*scale)}px system-ui`;
  ctx.textAlign = 'center';
  ctx.fillText(state.loadMass + ' kg', lx, my(200));

  // FORCE VECTOR: Load (downward purple/cyan arrow)
  const loadVecLen = Math.min(75, (p.loadForce / 980) * 75);
  ctx.strokeStyle = '#a78bfa'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(lx, my(242)); ctx.lineTo(lx, my(242 + loadVecLen)); ctx.stroke();
  ctx.fillStyle = '#a78bfa';
  ctx.beginPath(); ctx.moveTo(lx, my(242 + loadVecLen + 10));
  ctx.lineTo(lx - 7, my(242 + loadVecLen - 2)); ctx.lineTo(lx + 7, my(242 + loadVecLen - 2));
  ctx.closePath(); ctx.fill();
  ctx.font = '700 11px system-ui'; ctx.fillText(`F_load = ${p.loadForce.toFixed(0)}N`, lx, my(335));

  // FORCE VECTOR: Effort (downward amber arrow)
  const ex = mx(EFF_X);
  const effLen = Math.min(85, (state.appliedEffort / 900) * 85);
  ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.moveTo(ex, my(70)); ctx.lineTo(ex, my(70 + effLen)); ctx.stroke();
  ctx.fillStyle = '#fbbf24';
  ctx.beginPath(); ctx.moveTo(ex, my(70 + effLen + 12));
  ctx.lineTo(ex - 8, my(70 + effLen)); ctx.lineTo(ex + 8, my(70 + effLen));
  ctx.closePath(); ctx.fill();
  ctx.fillText(`F_effort = ${state.appliedEffort}N`, ex, my(55));

  // FORCE VECTOR: Fulcrum reaction (upward green arrow)
  const reactLen = Math.min(70, (p.fulcrumReaction / 1400) * 70);
  ctx.strokeStyle = '#22c55e'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(fx, my(218)); ctx.lineTo(fx, my(218 - reactLen)); ctx.stroke();
  ctx.fillStyle = '#22c55e';
  ctx.beginPath(); ctx.moveTo(fx, my(218 - reactLen - 10));
  ctx.lineTo(fx - 7, my(218 - reactLen)); ctx.lineTo(fx + 7, my(218 - reactLen));
  ctx.closePath(); ctx.fill();
  ctx.fillText(`R = ${p.fulcrumReaction.toFixed(0)}N`, fx, my(212 - reactLen));

  ctx.restore();

  // Labels on canvas
  ctx.fillStyle = '#94a3b8'; ctx.font = '600 11.5px system-ui'; ctx.textAlign = 'center';
  ctx.fillText(`Load Arm: ${Math.round(p.loadArm)} px`, (mx(LOAD_X)+fx)/2, my(302));
  ctx.fillText(`Effort Arm: ${Math.round(p.effortArm)} px`, (fx+mx(EFF_X))/2, my(302));
  ctx.fillStyle = '#fbbf24';
  ctx.fillText('FULCRUM', fx, my(312));

  // ==================== MICROSCOPIC X-RAY INSET (Top-Left) ====================
  const bx = 16, by = 16, bw = 205, bh = 92;
  ctx.fillStyle = 'rgba(5,12,26,0.92)';
  ctx.strokeStyle = '#38bdf877'; ctx.lineWidth = 1.5;
  ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, 10); ctx.fill(); ctx.stroke();

  ctx.fillStyle = '#38bdf8'; ctx.font = '700 10.5px system-ui'; ctx.textAlign = 'left';
  ctx.fillText('🔬 MICRO X-RAY: Beam Stress & Atoms', bx + 10, by + 17);

  // Draw atomic lattice inside beam inset
  const atoms = 11;
  for(let i=0; i<atoms; i++){
    const ax = bx + 16 + i * ((bw - 32) / (atoms - 1));
    const compression = Math.sin(state.xrayPhase + i * 0.7) * (1 + stressRatio * 3.5);
    const ay = by + 50 + compression * 0.8;
    const isNearPivot = Math.abs(ax - (bx + bw * (state.fulcrumX / 620))) < 26;
    ctx.fillStyle = isNearPivot ? '#fbbf24' : (p.lifted ? '#22c55e' : '#38bdf8');
    ctx.beginPath(); ctx.arc(ax, ay, isNearPivot ? 5 : 3.8, 0, Math.PI*2); ctx.fill();

    if(i < atoms - 1){
      ctx.strokeStyle = '#334155'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(ax, ay);
      ctx.lineTo(ax + (bw - 32)/(atoms - 1), by + 50 + Math.sin(state.xrayPhase + (i+1)*0.7)*(1+stressRatio*3.5)*0.8);
      ctx.stroke();
    }
  }
  ctx.fillStyle = '#94a3b8'; ctx.font = '9.5px system-ui';
  ctx.fillText(`Torque: τ_load=${(p.loadForce*p.loadArm/1000).toFixed(1)} vs τ_eff=${(state.appliedEffort*p.effortArm/1000).toFixed(1)}`, bx+10, by+82);

  // ==================== CANVAS-DRAWN GUIDED TOUR SPOTLIGHT (CLAMPED) ====================
  if(state.tourStep >= 0){
    const steps = [
      {x: LOAD_X, y: 200, r: 75, label: '1. LOAD (Weight = mg)'},
      {x: state.fulcrumX, y: 245, r: 70, label: '2. FULCRUM (Pivot & Reaction)'},
      {x: EFF_X, y: 125, r: 78, label: '3. EFFORT (Applied Force)'},
      {x: 118, y: 62, r: 82, label: '4. MICRO X-RAY (Internal Stress)'}
    ];
    const st = steps[Math.min(state.tourStep, steps.length - 1)];
    const cx = Math.max(60, Math.min(w - 60, mx(st.x)));
    const cy = Math.max(50, Math.min(h - 50, my(st.y)));
    const rad = Math.min(st.r, Math.min(w, h) * 0.22);

    // Dim everything outside circle
    ctx.save();
    ctx.fillStyle = 'rgba(2,6,18,0.68)';
    ctx.beginPath();
    ctx.rect(0, 0, w, h);
    ctx.arc(cx, cy, rad, 0, Math.PI * 2, true);
    ctx.fill('evenodd');
    ctx.restore();

    // Pulsing ring
    ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.arc(cx, cy, rad + Math.sin(state.xrayPhase*2)*3, 0, Math.PI*2); ctx.stroke();

    // Label pill clamped inside canvas
    const pillW = 210, pillH = 24;
    const px = Math.max(10, Math.min(w - pillW - 10, cx - pillW/2));
    const py = cy > 70 ? cy - rad - 30 : cy + rad + 8;
    ctx.fillStyle = '#0f172a'; ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.roundRect(px, py, pillW, pillH, 8); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#fbbf24'; ctx.font = '700 11.5px system-ui'; ctx.textAlign = 'center';
    ctx.fillText(st.label, px + pillW/2, py + 16);
  }
}

// ==================== CHALKBOARD + UI ====================
const maOut = document.getElementById('maOut');
const reqOut = document.getElementById('reqOut');
const loadOut = document.getElementById('loadOut');
const reactOut = document.getElementById('reactOut');
const eq1 = document.getElementById('eq1');
const eq2 = document.getElementById('eq2');
const eq3 = document.getElementById('eq3');
const engText = document.getElementById('engText');
const urduText = document.getElementById('urduText');

function updateUI(){
  const p = computePhysics();
  maOut.textContent = p.ma.toFixed(2);
  reqOut.textContent = p.requiredEffort.toFixed(1) + ' N';
  loadOut.textContent = p.loadForce.toFixed(1) + ' N';
  reactOut.textContent = p.fulcrumReaction.toFixed(0) + ' N';

  eq1.innerHTML = `1) Load Force: F<sub>load</sub> = m·g = <span class="hl-a">${state.loadMass} kg</span> × 9.8 = <span class="hl-a">${p.loadForce.toFixed(1)} N</span>`;
  eq2.innerHTML = `2) Mechanical Advantage: MA = <span class="hl-c">Effort Arm (${Math.round(p.effortArm)})</span> / <span class="hl-c">Load Arm (${Math.round(p.loadArm)})</span> = <span class="hl-c">${p.ma.toFixed(2)}</span>`;
  eq3.innerHTML = `3) Torque Balance: F<sub>effort</sub> = F<sub>load</sub> / MA = ${p.loadForce.toFixed(1)} / ${p.ma.toFixed(2)} = <span class="hl-g">${p.requiredEffort.toFixed(1)} N</span> &nbsp;(${p.lifted ? '✅ Lifted since Applied '+state.appliedEffort+'N' : '⏳ Need '+(p.requiredEffort-state.appliedEffort).toFixed(0)+'N more'})`;

  engText.textContent =
    `The ${state.loadMass} kg load creates ${p.loadForce.toFixed(1)} N downward force at ${Math.round(p.loadArm)} px from the pivot. ` +
    `Because the effort arm is ${Math.round(p.effortArm)} px, Mechanical Advantage is ${p.ma.toFixed(2)}×, reducing required effort to ${p.requiredEffort.toFixed(1)} N. ` +
    `Your applied effort is ${state.appliedEffort} N, so the beam is ${p.lifted ? 'rotated upward' : 'not yet lifting'}.`;

  urduText.textContent =
    `${state.loadMass} کلوگرام وزن سے ${p.loadForce.toFixed(1)} نیوٹن نیچے کی قوت پیدا ہوتی ہے۔ ` +
    `ایفورٹ بازو ${Math.round(p.effortArm)} اور لوڈ بازو ${Math.round(p.loadArm)} ہونے کی وجہ سے مکینیکل ایڈوانٹیج ${p.ma.toFixed(2)} ہے۔ ` +
    `مطلوبہ قوت ${p.requiredEffort.toFixed(1)} نیوٹن ہے جبکہ آپ کی لگائی گئی قوت ${state.appliedEffort} نیوٹن ہے۔`;

  drawGraph();
}

// ==================== GRAPH WITH GHOST TRACE ====================
const graph = document.getElementById('graphCanvas');
const gctx = graph.getContext('2d');
function drawGraph(){
  const w = graph.width, h = graph.height, maxN = 1500;
  gctx.clearRect(0,0,w,h);
  gctx.fillStyle = '#050c1a'; gctx.fillRect(0,0,w,h);

  gctx.strokeStyle = '#10213b'; gctx.lineWidth = 1;
  for(let y=20; y<h; y+=24){ gctx.beginPath(); gctx.moveTo(0,y); gctx.lineTo(w,y); gctx.stroke(); }

  // Applied effort line
  const appliedY = h - Math.min(h-8, (state.appliedEffort/maxN)*(h-8));
  gctx.strokeStyle = '#22c55e'; gctx.setLineDash([5,4]);
  gctx.beginPath(); gctx.moveTo(0,appliedY); gctx.lineTo(w,appliedY); gctx.stroke();
  gctx.setLineDash([]);

  // Required effort curve
  gctx.beginPath(); gctx.strokeStyle = '#38bdf8'; gctx.lineWidth = 2.2;
  for(let x=0; x<w; x++){
    const pivotAt = 150 + (x/w)*320;
    const la = Math.max(25, pivotAt - LOAD_X);
    const ea = Math.max(25, EFF_X - pivotAt);
    const req = (state.loadMass * 9.8) / (ea / la);
    const y = h - Math.min(h-8, (req/maxN)*(h-8));
    if(x===0) gctx.moveTo(x,y); else gctx.lineTo(x,y);
  }
  gctx.stroke();

  // Ghost sweep trace
  state.ghostTrace.forEach(gx => {
    const la = Math.max(25, gx - LOAD_X), ea = Math.max(25, EFF_X - gx);
    const req = (state.loadMass * 9.8) / (ea / la);
    const px = ((gx - 150)/320)*w;
    const py = h - Math.min(h-8, (req/maxN)*(h-8));
    gctx.fillStyle = '#f472b688';
    gctx.beginPath(); gctx.arc(px, py, 3, 0, Math.PI*2); gctx.fill();
  });

  // Current marker
  const curX = ((state.fulcrumX - 150)/320)*w;
  const p = computePhysics();
  const curY = h - Math.min(h-8, (p.requiredEffort/maxN)*(h-8));
  gctx.fillStyle = '#fbbf24';
  gctx.beginPath(); gctx.arc(curX, curY, 5, 0, Math.PI*2); gctx.fill();
}

// ==================== SAFE GUIDED TOUR ====================
const TOUR_DATA = [
  {title:'Step 1/4: The Load', en:'The load mass creates a downward force mg on the left arm.', ur:'بائیں طرف وزن نیچے کی قوت لگاتا ہے۔'},
  {title:'Step 2/4: The Fulcrum', en:'The pivot supports the beam and generates an upward reaction force.', ur:'فلاکرم بیم کو سہارا دیتا ہے اور اوپر کی قوت دیتا ہے۔'},
  {title:'Step 3/4: Effort & Arm Ratio', en:'Applying effort on a longer arm multiplies your force by Mechanical Advantage.', ur:'لمبے بازو پر قوت لگانے سے مکینیکل ایڈوانٹیج ملتی ہے۔'},
  {title:'Step 4/4: Micro X-Ray Stress', en:'Look at the X-Ray inset: atoms compress and stress shifts based on torque balance.', ur:'ایکس رے حصے میں ایٹم دباؤ اور ٹارک کا توازن دیکھیں۔'}
];

const tourInfo = document.getElementById('tourInfo');
const tourStartBtn = document.getElementById('tourStartBtn');
const tourNextBtn = document.getElementById('tourNextBtn');
const tourCloseBtn = document.getElementById('tourCloseBtn');

function speakBilingual(en, ur){
  try{
    window.speechSynthesis.cancel();
    const u1 = new SpeechSynthesisUtterance(en); u1.lang = 'en-US';
    const u2 = new SpeechSynthesisUtterance(ur); u2.lang = 'ur-PK';
    window.speechSynthesis.speak(u1);
    window.speechSynthesis.speak(u2);
  }catch(e){}
}

function setTourStep(i){
  if(i < 0 || i >= TOUR_DATA.length){
    state.tourStep = -1;
    tourInfo.innerHTML = '<b>Guided Tour:</b> Completed! You can replay anytime.';
    tourStartBtn.style.display = 'inline-block';
    tourNextBtn.style.display = 'none';
    tourCloseBtn.style.display = 'none';
    return;
  }
  state.tourStep = i;
  const d = TOUR_DATA[i];
  tourInfo.innerHTML = `<b>${d.title}</b> — ${d.en} <span class="rtl" style="display:inline; direction:rtl;">(${d.ur})</span>`;
  tourStartBtn.style.display = 'none';
  tourNextBtn.style.display = 'inline-block';
  tourNextBtn.textContent = (i === TOUR_DATA.length - 1) ? 'Finish ✓' : 'Next ▶';
  tourCloseBtn.style.display = 'inline-block';
  speakBilingual(d.en, d.ur);
}

tourStartBtn.onclick = () => setTourStep(0);
tourNextBtn.onclick = () => setTourStep(state.tourStep + 1);
tourCloseBtn.onclick = () => setTourStep(-1);

// ==================== AUTO-SWEEP EXPERIMENT ====================
document.getElementById('sweepBtn').onclick = () => {
  state.sweepActive = !state.sweepActive;
  state.ghostTrace = [];
  showToast(state.sweepActive ? '📈 Auto-Sweep running: sweeping fulcrum…' : '⏸ Auto-Sweep paused');
};

// ==================== CONTROLS & SPEECH ====================
const fulcrumRange = document.getElementById('fulcrumRange');
const massRange = document.getElementById('massRange');
const effortRange = document.getElementById('effortRange');

function syncSliders(){
  fulcrumRange.value = state.fulcrumX;
  massRange.value = state.loadMass;
  effortRange.value = state.appliedEffort;
  document.getElementById('fVal').textContent = state.fulcrumX;
  document.getElementById('mVal').textContent = state.loadMass;
  document.getElementById('aVal').textContent = state.appliedEffort;
}

fulcrumRange.oninput = e => {
  state.sweepActive = false;
  state.fulcrumX = +e.target.value;
  document.getElementById('fVal').textContent = state.fulcrumX;
  beep(300 + state.fulcrumX*0.35, 0.03, 'sine', 0.03);
  updateUI();
};
massRange.oninput = e => {
  state.loadMass = +e.target.value;
  document.getElementById('mVal').textContent = state.loadMass;
  updateUI();
};
effortRange.oninput = e => {
  state.appliedEffort = +e.target.value;
  document.getElementById('aVal').textContent = state.appliedEffort;
  beep(420, 0.03, 'triangle', 0.03);
  updateUI();
};

document.getElementById('resetBtn').onclick = () => {
  state.fulcrumX = 310; state.loadMass = 50; state.appliedEffort = 250;
  state.sweepActive = false; state.ghostTrace = []; setTourStep(-1);
  syncSliders(); updateUI(); showToast('↺ Observatory reset');
};

document.getElementById('speakBtn').onclick = () => {
  const p = computePhysics();
  const msg = `اس لیور میں مکینیکل ایڈوانٹیج ${p.ma.toFixed(2)} ہے۔ مطلوبہ قوت ${p.requiredEffort.toFixed(0)} نیوٹن اور آپ کی قوت ${state.appliedEffort} نیوٹن ہے۔`;
  try{
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(msg);
    u.lang = 'ur-PK';
    window.speechSynthesis.speak(u);
  }catch(e){}
  showToast('🔊 Urdu Professor speaking…');
};

// Direct drag of fulcrum on canvas
canvas.addEventListener('pointerdown', e => {
  const rect = canvas.getBoundingClientRect();
  const worldX = ((e.clientX - rect.left - 24) / (rect.width - 48)) * 620;
  if(Math.abs(worldX - state.fulcrumX) < 45){
    state.dragging = true; state.sweepActive = false;
    canvas.setPointerCapture(e.pointerId);
  }
});
canvas.addEventListener('pointermove', e => {
  if(!state.dragging) return;
  const rect = canvas.getBoundingClientRect();
  const worldX = ((e.clientX - rect.left - 24) / (rect.width - 48)) * 620;
  state.fulcrumX = Math.max(150, Math.min(470, Math.round(worldX)));
  syncSliders(); updateUI();
});
canvas.addEventListener('pointerup', () => { state.dragging = false; });

// ==================== TOAST ====================
const toast = document.getElementById('toast');
let toastTimer = null;
function showToast(msg){
  toast.textContent = msg; toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(()=>toast.classList.remove('show'), 2000);
}

// ==================== MCQ ====================
const quiz = [
  { q: "In a Class 1 lever, where is the fulcrum located?", opts: ["Between load and effort", "At the very end", "Above the load"], ans: 0 },
  { q: "To reduce the required effort for a heavy load, you should:", opts: ["Increase effort arm length", "Decrease effort arm length", "Remove the pivot"], ans: 0 },
  { q: "Mechanical Advantage is defined as:", opts: ["Effort Arm ÷ Load Arm", "Load × Gravity", "Load Arm + Effort Arm"], ans: 0 }
];
const mcqBox = document.getElementById('mcqBox');
quiz.forEach((item, i) => {
  const div = document.createElement('div');
  div.innerHTML = `<p style="margin:8px 0 4px 0;"><b>Q${i+1}:</b> ${item.q}</p>`;
  item.opts.forEach((opt, j) => {
    const b = document.createElement('button');
    b.className = 'quiz-btn'; b.textContent = opt;
    b.onclick = () => {
      b.classList.add(j === item.ans ? 'correct' : 'wrong');
      beep(j === item.ans ? 660 : 180, 0.12, 'sine', 0.08);
      if(j === item.ans) b.textContent += ' ✓ Correct';
    };
    div.appendChild(b);
  });
  mcqBox.appendChild(div);
});

// ==================== CONFETTI ====================
const cc = document.getElementById('confettiCanvas');
const cctx = cc.getContext('2d');
let conf = [];
function resizeConf(){ cc.width = window.innerWidth; cc.height = window.innerHeight; }
window.addEventListener('resize', resizeConf); resizeConf();
function fireConfetti(){
  conf = Array.from({length:90}, ()=>({
    x: window.innerWidth/2, y: window.innerHeight/2,
    vx: (Math.random()-0.5)*12, vy: (Math.random()-0.8)*12,
    color: ['#38bdf8','#fbbf24','#22c55e','#a78bfa'][Math.floor(Math.random()*4)],
    size: 5 + Math.random()*4, life: 75
  }));
  requestAnimationFrame(animConf);
}
function animConf(){
  cctx.clearRect(0,0,cc.width,cc.height);
  let alive = false;
  conf.forEach(p=>{
    if(p.life > 0){
      alive = true; p.x += p.vx; p.y += p.vy; p.vy += 0.25; p.life--;
      cctx.fillStyle = p.color; cctx.fillRect(p.x, p.y, p.size, p.size);
    }
  });
  if(alive) requestAnimationFrame(animConf);
}

// ==================== ANIMATION LOOP ====================
let lastLifted = false;
function loop(){
  state.xrayPhase += 0.08;

  if(state.sweepActive){
    state.fulcrumX += state.sweepDir * 1.6;
    if(state.fulcrumX >= 465){ state.fulcrumX = 465; state.sweepDir = -1; }
    if(state.fulcrumX <= 155){ state.fulcrumX = 155; state.sweepDir = 1; }
    syncSliders();
    state.ghostTrace.push(state.fulcrumX);
    if(state.ghostTrace.length > 80) state.ghostTrace.shift();
    updateUI();
  }

  const p = computePhysics();
  if(p.lifted && !lastLifted){
    fireConfetti(); beep(660, 0.16, 'triangle', 0.07);
    showToast('✅ Lifted! Torque balance achieved');
  }
  lastLifted = p.lifted;

  drawObservatory();
  requestAnimationFrame(loop);
}

fitCanvas();
syncSliders();
updateUI();
loop();
</script>
</body>
</html>"""

# ---------------- UPDATED STUNNING TEACHING PROMPT ----------------
AWARD_PROMPT = """
You are a world-class scientific visualization engineer and master STEM professor (like 3Blue1Brown + PhET + Apple Keynote).
Create a JAW-DROPPING, SINGLE-FILE interactive TEACHING OBSERVATORY in HTML5 + CSS + Canvas/SVG + JS for:
"{topic}"

Grounding reference:
{context}

DO NOT make a generic game or basic sliders widget. Build an awe-inspiring TEACHING & VISUALIZATION instrument with ALL of these:

1. MACRO SIMULATION + MICROSCOPIC X-RAY INSET on the same canvas:
   - Main area: full interactive physical diagram with real-time animated physics (motion, rotation, flow, waves).
   - Corner inset box: "Micro X-Ray" view showing internal mechanism (e.g., atomic lattice compression, electron drift, particles, magnetic lines, or molecules) reacting live to parameters.
2. LIVE FREE-BODY / VECTOR / FIELD OVERLAYS:
   - Draw arrows/vectors directly on the diagram whose lengths scale with real calculated values (forces, velocities, currents, pressure) with numeric labels.
3. LIVE CHALKBOARD DERIVATION PANEL:
   - Show 3 step-by-step formula lines with live substituted values and color-coded highlights (e.g., F=mg, MA=ratio, Torque balance). Updates dynamically as sliders change.
4. SAFE CANVAS-DRAWN GUIDED TOUR (NO CSS SPOTLIGHT BUGS):
   - A dedicated normal-flow tour bar above the canvas with [Start Guided Tour] and [Next ▶] buttons so buttons can NEVER go offscreen or become unclickable.
   - Spotlight is drawn INSIDE the Canvas 2D loop using an evenodd clipping mask with clamped coordinates so it never clips out of bounds.
   - 4 teaching steps with bilingual English + Urdu voice narration (window.speechSynthesis).
5. PROFESSOR AUTO-SWEEP EXPERIMENT:
   - Button that smoothly sweeps a key variable, leaves a glowing ghost trace on the live curve graph, and demonstrates the concept dynamically.
6. REAL-TIME CURVE GRAPH (Canvas 2D) + BILINGUAL PROFESSOR NOTES (English + RTL Urdu with unicode-bidi:plaintext).
7. 3-QUESTION CONCEPT MASTERY CHECK with instant feedback.

CRITICAL SAFETY & OUTPUT RULES:
- Use ONLY vanilla HTML/CSS/JS + inline SVG/Canvas. NO external CDNs or libraries.
- Verify every getElementById matches an existing HTML id. No syntax errors.
- Never use a floating CSS spotlight that can drift; draw tour highlights inside canvas with clamped bounds.
- No health/medical/anatomy content.
- Return ONLY valid HTML from <!DOCTYPE html> to </html>. No markdown fences.
"""

# ---------------- Sidebar ----------------
with st.sidebar:
    st.header("⚡ Observatory Controls")
    mode = st.radio("Mode", ["🧪 Upload & Build Lab", "🔬 Instant Observatory Demo (Offline)"], index=0)
    st.caption("Macro + Micro X-Ray • Live Chalkboard • Clamped Guided Tour • Zero credit burn.")

if mode == "🔬 Instant Observatory Demo (Offline)":
    components.html(OBSERVATORY_HTML, height=1180, scrolling=True)
    st.stop()

# ---------------- Upload & Build ----------------
uploaded = st.file_uploader("Upload a sample STEM diagram (Physics / Geography / Math)", type=["jpg", "jpeg", "png"])
col_left, col_right = st.columns([1, 1.65])

with col_left:
    if uploaded:
        image = Image.open(uploaded)
        st.image(image, caption="Sample Diagram Input", width="stretch")
    else:
        image = None
        st.info("👈 Upload a diagram (e.g., sample_circuit.png or sample_lever.png) or switch to **Instant Observatory Demo**.")

    st.divider()
    c1, c2 = st.columns(2)
    with c1:
        build_btn = st.button("⚡ Build Observatory Lab", type="primary", disabled=(image is None), width="stretch")
    with c2:
        demo_btn = st.button("🔬 Load Instant Demo", width="stretch")
    st.caption("⚠️ Sample/fake images only. Non-health STEM only.")

with col_right:
    if demo_btn:
        components.html(OBSERVATORY_HTML, height=1180, scrolling=True)
        st.stop()

    if build_btn and image is not None:
        with st.spinner("1/4 Identifying exact diagram concept…"):
            identify_prompt = (
                "Identify the exact STEM textbook concept in this diagram in 3–8 English words "
                "(e.g., 'Simple Series Electric Circuit', 'The Class 1 Lever', 'The Water Cycle'). "
                "If human anatomy/medical, reply UNSUPPORTED. Return ONLY the title."
            )
            try:
                topic = gen_text(identify_prompt, image).strip().split("\n")[0].strip().strip('"')
            except Exception as e:
                st.error(f"Identification error: {e}")
                components.html(OBSERVATORY_HTML, height=1180, scrolling=True)
                st.stop()

        if topic.upper() == "UNSUPPORTED":
            st.error("🚫 Health/anatomy topics are excluded from this competition demo.")
            st.stop()

        st.success(f"✅ Identified Topic: **{topic}**")

        with st.spinner("2/4 Grounding in public sources…"):
            context = wiki_summary(topic)

        with st.spinner("3/4 Engineering teaching observatory (X-Ray + Vectors + Chalkboard)…"):
            try:
                lab_prompt = AWARD_PROMPT.format(topic=topic, context=context)
                html_lab = clean_html(gen_text(lab_prompt, image, timeout=65))
                if "<html" not in html_lab.lower():
                    raise RuntimeError("Invalid HTML returned")
            except Exception as e:
                st.warning(f"Generation fallback triggered ({e}).")
                html_lab = OBSERVATORY_HTML

        st.subheader("🚀 Live Interactive Teaching Observatory")
        components.html(html_lab, height=1180, scrolling=True)

        st.divider()
        st.subheader("📝 Bonus: Auto-Generated Bilingual Board Exam Sheet")
        if st.button("Generate Exam Worksheet & Answer Key"):
            with st.spinner("Generating FBISE/Punjab Board style questions…"):
                exam_prompt = f"""
                Create a 5-question short board-exam worksheet on "{topic}" for Pakistani Grade 9–10 students.
                Include 3 MCQs, 2 conceptual questions, full answer key, English AND Urdu (RTL).
                Grounding: {context}
                """
                try:
                    st.markdown(gen_text(exam_prompt))
                except Exception as e:
                    st.error(f"Exam generator failed: {e}")

        with st.expander("💬 Ask BoardLab AI Professor"):
            q = st.text_input("Ask a question (e.g., 'Why does moving the fulcrum right reduce required effort?')")
            if q:
                with st.spinner("Professor thinking…"):
                    try:
                        st.write(gen_text(f"Topic: {topic}\nContext: {context}\nQuestion: {q}\nAnswer in English and Urdu."))
                    except Exception as e:
                        st.error(f"Tutor error: {e}")

        with st.expander("🔎 Grounding Source"):
            st.write(context)
