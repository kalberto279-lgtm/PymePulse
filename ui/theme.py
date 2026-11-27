"""Identidad visual de PymePulse: CSS global, plantilla de Plotly y componentes HTML.

- Fondo «aurora» animado (capas de gradientes radiales que se desplazan lentamente).
- Barra lateral oscura con navegación tipo píldora.
- Tarjetas de cristal (glassmorphism), botones con destello y entradas con foco luminoso.
- Las gráficas usan una paleta categórica validada para daltonismo (ver PALETTE).

Imagen opcional: coloque `hero.jpg|png|webp` en ui/assets/ y se usará como fondo del héroe.
"""
import base64
import html
from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

ASSETS = Path(__file__).resolve().parent / "assets"

# Paleta de gráficas: orden fijo validado (CVD ΔE ≥ 8 entre pares adyacentes). No reordenar.
PALETTE = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SEQUENTIAL = ["#f4f8fe", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]
INK, INK_2, GRID = "#191919", "#666666", "#e7e7e7"

# Colores de marca (decoración de la interfaz, no de datos).
ACCENTS = ["#7C3AED", "#2563EB", "#06B6D4", "#10B981", "#F59E0B", "#EC4899"]

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
  --ink:#0B1020; --ink-2:#5B6478; --line:rgba(15,23,42,.08);
  --glass:rgba(255,255,255,.72); --glass-strong:rgba(255,255,255,.86);
  --violet:#7C3AED; --blue:#2563EB; --cyan:#06B6D4; --pink:#EC4899; --amber:#F59E0B; --green:#10B981;
  --brand:linear-gradient(120deg,#7C3AED 0%,#2563EB 45%,#06B6D4 100%);
  --ease:cubic-bezier(.22,1,.36,1);
}
html, body, .stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button,
.stApp h1, .stApp h2, .stApp h3, .stApp h4, [data-testid="stMarkdownContainer"] {
  font-family:'Plus Jakarta Sans', system-ui, -apple-system, 'Segoe UI', sans-serif;
}
[data-testid="stIconMaterial"] { font-family:'Material Symbols Rounded' !important; }
#MainMenu, footer, [data-testid="stDecoration"] { display:none !important; }
[data-testid="stHeader"] { background:transparent; }
.block-container { padding-top:1.6rem; padding-bottom:4rem; max-width:1320px; }

/* ── Fondo aurora animado ─────────────────────────────────────────── */
.stApp { background:#F5F6FC; isolation:isolate; }
[data-testid="stAppViewContainer"], [data-testid="stMain"] { background:transparent; }
.stApp::before, .stApp::after {
  content:""; position:fixed; inset:-20%; z-index:-1; pointer-events:none; filter:blur(70px); opacity:.55;
}
.stApp::before {
  background:
    radial-gradient(38% 42% at 15% 20%, rgba(124,58,237,.55), transparent 70%),
    radial-gradient(34% 40% at 85% 15%, rgba(6,182,212,.50), transparent 70%),
    radial-gradient(40% 45% at 75% 85%, rgba(236,72,153,.38), transparent 70%);
  animation:auroraA 26s ease-in-out infinite alternate;
}
.stApp::after {
  background:
    radial-gradient(32% 38% at 30% 80%, rgba(245,158,11,.36), transparent 70%),
    radial-gradient(30% 35% at 55% 40%, rgba(37,99,235,.30), transparent 70%),
    radial-gradient(28% 30% at 95% 55%, rgba(16,185,129,.30), transparent 70%);
  animation:auroraB 32s ease-in-out infinite alternate;
}
@keyframes auroraA { 0%{transform:translate(0,0) rotate(0) scale(1)} 50%{transform:translate(6%,-4%) rotate(8deg) scale(1.08)} 100%{transform:translate(-5%,5%) rotate(-6deg) scale(1)} }
@keyframes auroraB { 0%{transform:translate(0,0) scale(1.05)} 50%{transform:translate(-7%,3%) scale(.95)} 100%{transform:translate(4%,-6%) scale(1.1)} }

/* ── Animaciones base ─────────────────────────────────────────────── */
@keyframes fadeUp { from{opacity:0; transform:translateY(22px)} to{opacity:1; transform:none} }
@keyframes fadeIn { from{opacity:0} to{opacity:1} }
@keyframes gradientShift { 0%{background-position:0% 50%} 50%{background-position:100% 50%} 100%{background-position:0% 50%} }
@keyframes float { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-18px)} }
@keyframes pulse { 0%{box-shadow:0 0 0 0 rgba(16,185,129,.7)} 70%{box-shadow:0 0 0 10px rgba(16,185,129,0)} 100%{box-shadow:0 0 0 0 rgba(16,185,129,0)} }
@keyframes shine { from{transform:translateX(-120%) skewX(-20deg)} to{transform:translateX(220%) skewX(-20deg)} }
@keyframes marquee { from{transform:translateX(0)} to{transform:translateX(-50%)} }
@keyframes grow { from{transform:scaleX(0)} to{transform:scaleX(1)} }
@keyframes beat { 0%,100%{transform:scale(1)} 15%{transform:scale(1.18)} 30%{transform:scale(1)} 45%{transform:scale(1.1)} }
@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation:none !important; transition:none !important; } }

/* ── Barra lateral ────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
  background:linear-gradient(170deg,#0B1020 0%,#1B1446 55%,#0E2A47 100%);
  border-right:1px solid rgba(255,255,255,.06);
}
[data-testid="stSidebar"] p, [data-testid="stSidebar"] label, [data-testid="stSidebar"] span,
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#CBD5E1; }
[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.08); }
.brand { display:flex; align-items:center; gap:12px; padding:6px 4px 18px; animation:fadeIn .8s ease both; }
.brand .logo { width:44px; height:44px; border-radius:14px; display:grid; place-items:center; flex:none;
  background:var(--brand); background-size:200% 200%; animation:gradientShift 6s ease infinite;
  box-shadow:0 10px 30px rgba(124,58,237,.45); }
.brand .logo svg { width:26px; height:26px; animation:beat 2.4s ease-in-out infinite; }
.brand .name { font-size:1.45rem; font-weight:800; letter-spacing:-.03em; line-height:1;
  background:linear-gradient(90deg,#fff,#C4B5FD,#67E8F9,#fff); background-size:300% 100%;
  -webkit-background-clip:text; background-clip:text; color:transparent; animation:gradientShift 8s linear infinite; }
.brand .sub { font-size:.72rem; color:#94A3B8 !important; letter-spacing:.08em; text-transform:uppercase; margin-top:5px; }
.navlabel { font-size:.68rem; letter-spacing:.14em; text-transform:uppercase; color:#64748B !important; margin:4px 6px 8px; font-weight:700; }
[data-testid="stSidebar"] [role="radiogroup"] { gap:4px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  width:100%; padding:11px 14px; border-radius:14px; margin:0; cursor:pointer;
  transition:background .25s var(--ease), transform .25s var(--ease), box-shadow .25s var(--ease);
}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:not([data-testid="stMarkdownContainer"]) { display:none; }
[data-testid="stSidebar"] [role="radiogroup"] > div { width:100%; }
[data-testid="stSidebar"] [role="radiogroup"] label p { color:#CBD5E1; font-weight:600; font-size:.95rem; }
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background:rgba(255,255,255,.07); transform:translateX(4px); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background:linear-gradient(120deg,rgba(124,58,237,.9),rgba(37,99,235,.9)); box-shadow:0 10px 24px rgba(79,70,229,.45);
}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color:#fff; }
.side-card { margin-top:8px; padding:14px 16px; border-radius:16px; background:rgba(255,255,255,.05);
  border:1px solid rgba(255,255,255,.08); font-size:.82rem; color:#CBD5E1; }
.side-card b { color:#fff; }
.side-card .live { display:inline-block; width:8px; height:8px; border-radius:50%; background:#10B981; margin-right:8px; animation:pulse 2s infinite; }

/* ── Héroe ────────────────────────────────────────────────────────── */
.hero { position:relative; overflow:hidden; border-radius:30px; padding:72px 56px 64px; color:#fff; margin-bottom:26px;
  background:linear-gradient(125deg,#0B1020 0%,#2E1065 30%,#1D4ED8 65%,#0891B2 100%); background-size:260% 260%;
  animation:gradientShift 16s ease infinite, fadeUp .9s var(--ease) both; box-shadow:0 30px 60px -20px rgba(46,16,101,.55); }
.hero.img { background-size:cover; background-position:center; animation:fadeUp .9s var(--ease) both; }
.hero::after { content:""; position:absolute; inset:0; pointer-events:none; opacity:.18;
  background-image:linear-gradient(rgba(255,255,255,.25) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.25) 1px,transparent 1px);
  background-size:42px 42px; mask-image:radial-gradient(ellipse at 70% 30%,#000 10%,transparent 70%); }
.hero h1 { font-size:clamp(2.2rem,4.6vw,4rem); line-height:1.04; font-weight:800; letter-spacing:-.04em; margin:0 0 16px; color:#fff; position:relative; z-index:1; }
.hero h1 .grad { background:linear-gradient(90deg,#FDE68A,#F9A8D4,#A5F3FC,#FDE68A); background-size:300% 100%;
  -webkit-background-clip:text; background-clip:text; color:transparent; animation:gradientShift 6s linear infinite; }
.hero p { font-size:1.15rem; max-width:620px; opacity:.9; margin:0; position:relative; z-index:1; line-height:1.6; }
.hero .badge { display:inline-flex; align-items:center; gap:9px; background:rgba(255,255,255,.12); padding:7px 16px;
  border:1px solid rgba(255,255,255,.18); border-radius:99px; font-size:.82rem; margin-bottom:22px; backdrop-filter:blur(8px);
  position:relative; z-index:1; font-weight:600; letter-spacing:.02em; }
.hero .dot { width:9px; height:9px; border-radius:50%; background:#34D399; animation:pulse 2s infinite; }
.orb { position:absolute; border-radius:50%; filter:blur(2px); animation:float 8s ease-in-out infinite; z-index:0; }
.orb.a { width:300px; height:300px; right:-70px; top:-90px; background:radial-gradient(circle at 30% 30%,#67E8F9,#2563EB 70%); opacity:.45; }
.orb.b { width:180px; height:180px; right:250px; bottom:-70px; background:radial-gradient(circle at 30% 30%,#FDE68A,#EC4899 75%); opacity:.45; animation-delay:-3s; }
.orb.c { width:80px; height:80px; right:120px; bottom:70px; background:radial-gradient(circle at 30% 30%,#fff,#A78BFA); opacity:.55; animation-delay:-5s; }
.hero .chips { display:flex; flex-wrap:wrap; gap:10px; margin-top:28px; position:relative; z-index:1; }
.hero .chip { padding:8px 14px; border-radius:12px; background:rgba(255,255,255,.1); border:1px solid rgba(255,255,255,.16);
  font-size:.85rem; font-weight:600; backdrop-filter:blur(6px); }

/* ── Cinta animada ────────────────────────────────────────────────── */
.ticker { overflow:hidden; border-radius:16px; background:var(--glass); border:1px solid var(--line); backdrop-filter:blur(14px);
  margin:0 0 22px; mask-image:linear-gradient(90deg,transparent,#000 6%,#000 94%,transparent); animation:fadeIn 1s ease both; }
.ticker .track { display:flex; width:max-content; animation:marquee 40s linear infinite; }
.ticker:hover .track { animation-play-state:paused; }
.ticker .item { padding:12px 26px; font-size:.88rem; color:var(--ink-2); white-space:nowrap; font-weight:500; }
.ticker .item b { color:var(--ink); font-weight:700; }
.ticker .item .up { color:#047857; font-weight:700; }
.ticker .item .warn { color:#B45309; font-weight:700; }

/* ── Encabezados de sección ───────────────────────────────────────── */
.sec { margin:30px 0 16px; animation:fadeUp .7s var(--ease) both; }
.sec .eyebrow { display:inline-block; font-size:.72rem; font-weight:800; letter-spacing:.14em; text-transform:uppercase;
  padding:5px 12px; border-radius:99px; color:#fff; background:var(--brand); background-size:200% 200%;
  animation:gradientShift 8s ease infinite; margin-bottom:10px; }
.sec h2 { font-size:clamp(1.6rem,2.6vw,2.2rem); font-weight:800; letter-spacing:-.03em; margin:0; color:var(--ink); }
.sec p { margin:6px 0 0; color:var(--ink-2); font-size:1rem; }
.sec .bar { height:4px; width:72px; border-radius:4px; background:var(--brand); margin-top:12px; transform-origin:left; animation:grow .9s var(--ease) .2s both; }

/* ── Tarjetas, KPIs y paneles de cristal ──────────────────────────── */
.grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:16px; margin-bottom:8px; }
.card, .kpi { background:var(--glass); backdrop-filter:blur(16px); -webkit-backdrop-filter:blur(16px);
  border:1px solid rgba(255,255,255,.7); border-radius:22px; padding:22px; position:relative; overflow:hidden;
  box-shadow:0 1px 0 rgba(255,255,255,.8) inset, 0 12px 30px -14px rgba(15,23,42,.18);
  transition:transform .35s var(--ease), box-shadow .35s var(--ease); animation:fadeUp .7s var(--ease) both; }
.card:hover, .kpi:hover { transform:translateY(-6px); box-shadow:0 1px 0 rgba(255,255,255,.8) inset, 0 26px 44px -16px rgba(79,70,229,.35); }
.card .ico { width:48px; height:48px; border-radius:14px; display:grid; place-items:center; margin-bottom:14px; color:#fff; }
.card .ico svg { width:24px; height:24px; }
.card h3 { margin:0 0 6px; font-size:1.1rem; font-weight:700; color:var(--ink); }
.card p { margin:0; color:var(--ink-2); font-size:.92rem; line-height:1.55; }
.kpi::before { content:""; position:absolute; left:0; top:0; height:4px; width:100%; background:var(--c,var(--brand));
  transform-origin:left; animation:grow 1s var(--ease) both; }
.kpi::after { content:""; position:absolute; width:140px; height:140px; right:-50px; top:-50px; border-radius:50%;
  background:var(--c,#7C3AED); opacity:.10; }
.kpi .lab { font-size:.74rem; font-weight:700; text-transform:uppercase; letter-spacing:.09em; color:var(--ink-2); }
.kpi .val { font-size:clamp(1.6rem,2.2vw,2.15rem); font-weight:800; letter-spacing:-.035em; color:var(--ink); margin:8px 0 4px; }
.kpi .sub { font-size:.82rem; color:var(--ink-2); font-weight:600; }
/* Sin backdrop-filter ni transform aquí: rompen la pantalla completa de gráficas y tablas. */
[class*="st-key-glass"] { background:var(--glass-strong);
  border:1px solid rgba(255,255,255,.7); border-radius:22px; padding:18px 20px 10px;
  box-shadow:0 1px 0 rgba(255,255,255,.8) inset, 0 12px 30px -14px rgba(15,23,42,.18); animation:fadeIn .8s ease both; }
[data-testid="stPlotlyChart"] [data-testid="stElementToolbar"] { display:none; }
.panel-title { font-weight:700; font-size:1.02rem; color:var(--ink); margin:0 0 2px; }
.panel-sub { font-size:.84rem; color:var(--ink-2); margin:0 0 6px; }
[data-testid="stMetric"] { background:var(--glass); backdrop-filter:blur(14px); border:1px solid rgba(255,255,255,.7);
  border-radius:20px; padding:18px 20px; transition:transform .3s var(--ease), box-shadow .3s var(--ease); animation:fadeUp .6s var(--ease) both; }
[data-testid="stMetric"]:hover { transform:translateY(-4px); box-shadow:0 18px 34px -14px rgba(79,70,229,.3); }
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"], [data-testid="stGraphVizChart"] { animation:fadeIn .8s ease both; }
[data-testid="stDataFrame"] { border-radius:16px; overflow:hidden; border:1px solid var(--line); }

/* ── Botones ──────────────────────────────────────────────────────── */
.stButton > button, .stDownloadButton > button, .stFormSubmitButton > button {
  position:relative; overflow:hidden; border-radius:14px; font-weight:700; padding:.62rem 1.25rem; letter-spacing:.01em;
  border:1px solid rgba(15,23,42,.10); background:rgba(255,255,255,.85); color:var(--ink);
  transition:transform .25s var(--ease), box-shadow .25s var(--ease), background .25s; }
.stButton > button:hover, .stDownloadButton > button:hover, .stFormSubmitButton > button:hover {
  transform:translateY(-2px); box-shadow:0 12px 24px -10px rgba(79,70,229,.45); border-color:rgba(124,58,237,.35); color:var(--violet); }
.stButton > button:active, .stDownloadButton > button:active, .stFormSubmitButton > button:active { transform:translateY(0) scale(.97); }
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primaryFormSubmit"], .stDownloadButton > button[kind="primary"] {
  background:var(--brand); background-size:200% 200%; animation:gradientShift 6s ease infinite; border:none; color:#fff;
  box-shadow:0 10px 24px -8px rgba(79,70,229,.6); }
.stButton > button[kind="primary"]:hover, .stFormSubmitButton > button[kind="primaryFormSubmit"]:hover,
.stDownloadButton > button[kind="primary"]:hover { color:#fff; box-shadow:0 16px 32px -8px rgba(79,70,229,.7); }
.stButton > button::after, .stDownloadButton > button::after, .stFormSubmitButton > button::after {
  content:""; position:absolute; top:0; left:0; width:40%; height:100%; pointer-events:none;
  background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent); transform:translateX(-120%) skewX(-20deg); }
.stButton > button:hover::after, .stDownloadButton > button:hover::after, .stFormSubmitButton > button:hover::after { animation:shine .8s ease; }
[data-testid="stSidebar"] .stButton > button { background:rgba(255,255,255,.08); color:#E2E8F0; border-color:rgba(255,255,255,.12); }
[data-testid="stSidebar"] .stButton > button:hover { color:#fff; background:rgba(255,255,255,.14); }

/* ── Entradas, pestañas y avisos ──────────────────────────────────── */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="textarea"], .stDateInput > div > div {
  border-radius:12px !important; transition:box-shadow .25s, border-color .25s; }
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within, [data-baseweb="textarea"]:focus-within {
  box-shadow:0 0 0 4px rgba(124,58,237,.16); border-color:var(--violet) !important; }
[data-baseweb="tab-list"] { gap:6px; background:var(--glass); padding:6px; border-radius:16px; border:1px solid var(--line);
  backdrop-filter:blur(12px); width:fit-content; max-width:100%; overflow-x:auto; }
[data-baseweb="tab"] { border-radius:11px; padding:8px 16px !important; font-weight:600; transition:all .25s var(--ease); }
[data-baseweb="tab"][aria-selected="true"] { background:var(--brand); color:#fff !important; box-shadow:0 8px 18px -6px rgba(79,70,229,.55); }
[data-baseweb="tab"][aria-selected="true"] p { color:#fff; }
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] { display:none; }
[data-testid="stAlert"] { border-radius:16px; backdrop-filter:blur(10px); animation:fadeUp .5s var(--ease) both; }
[data-testid="stForm"] { background:var(--glass-strong); border:1px solid rgba(255,255,255,.7);
  border-radius:22px; padding:22px; }
[data-testid="stExpander"] details { border-radius:16px; background:var(--glass); backdrop-filter:blur(12px); }
.stSlider [role="slider"] { box-shadow:0 0 0 6px rgba(124,58,237,.18); }

/* ── Ticket de venta ──────────────────────────────────────────────── */
.receipt { background:#fff; border-radius:20px; padding:22px 22px 18px; position:relative; animation:fadeUp .5s var(--ease) both;
  box-shadow:0 20px 40px -18px rgba(15,23,42,.3); border:1px solid var(--line); }
.receipt::after { content:""; position:absolute; left:0; right:0; bottom:-10px; height:12px;
  background:radial-gradient(circle at 8px 0,transparent 8px,#fff 8.5px) repeat-x; background-size:16px 12px; }
.receipt h4 { margin:0 0 2px; font-size:1rem; font-weight:800; color:var(--ink); }
.receipt .meta { font-size:.78rem; color:var(--ink-2); margin-bottom:12px; }
.receipt .row { display:flex; justify-content:space-between; gap:12px; padding:8px 0; border-bottom:1px dashed #E2E8F0;
  font-size:.9rem; animation:fadeUp .4s var(--ease) both; }
.receipt .row span:first-child { color:var(--ink); } .receipt .row .q { color:var(--ink-2); font-size:.8rem; }
.receipt .row span:last-child { font-variant-numeric:tabular-nums; font-weight:600; color:var(--ink); }
.receipt .total { display:flex; justify-content:space-between; align-items:baseline; margin-top:14px; }
.receipt .total span:first-child { font-size:.78rem; font-weight:800; letter-spacing:.1em; text-transform:uppercase; color:var(--ink-2); }
.receipt .total span:last-child { font-size:2rem; font-weight:800; letter-spacing:-.03em;
  background:var(--brand); -webkit-background-clip:text; background-clip:text; color:transparent; }
.empty { text-align:center; padding:34px 16px; color:var(--ink-2); border:2px dashed rgba(124,58,237,.25); border-radius:20px;
  background:rgba(255,255,255,.5); animation:fadeIn .6s ease both; }
.empty b { display:block; color:var(--ink); font-size:1.02rem; margin-bottom:4px; }

/* ── Etiquetas de estado (siempre con texto, nunca solo color) ───── */
.pill { display:inline-flex; align-items:center; gap:6px; padding:3px 10px; border-radius:99px; font-size:.78rem; font-weight:700; }
.pill.crit { background:#FDECEC; color:#B42318; } .pill.warn { background:#FEF4E2; color:#92400E; } .pill.ok { background:#E7F7EC; color:#006C10; }
/* ── Animaciones extra ────────────────────────────────────────────── */
@keyframes pop { 0%{opacity:0; transform:scale(.6)} 60%{transform:scale(1.06)} 100%{opacity:1; transform:scale(1)} }
@keyframes slideIn { from{opacity:0; transform:translateX(40px)} to{opacity:1; transform:none} }
@keyframes twinkle { 0%,100%{opacity:.15; transform:scale(.6)} 50%{opacity:1; transform:scale(1)} }
@keyframes wiggle { 0%,100%{transform:rotate(0)} 25%{transform:rotate(-10deg)} 75%{transform:rotate(10deg)} }
@keyframes ring { 0%{transform:scale(.8); opacity:.7} 100%{transform:scale(2.2); opacity:0} }
.kpi .val { animation:pop .7s var(--ease) both; animation-delay:inherit; }
.card:hover .ico { animation:wiggle .5s ease; }
.hero .star { position:absolute; width:4px; height:4px; border-radius:50%; background:#fff; box-shadow:0 0 8px #fff;
  animation:twinkle 3s ease-in-out infinite; z-index:0; }
.feed { display:flex; flex-direction:column; gap:10px; }
.feed .it { display:flex; align-items:center; gap:14px; padding:12px 16px; border-radius:16px; background:var(--glass-strong);
  border:1px solid rgba(255,255,255,.7); box-shadow:0 8px 20px -14px rgba(15,23,42,.25); animation:slideIn .6s var(--ease) both;
  transition:transform .25s var(--ease); }
.feed .it:hover { transform:translateX(6px); }
.feed .ic { position:relative; width:38px; height:38px; border-radius:12px; display:grid; place-items:center; flex:none; color:#fff; }
.feed .ic svg { width:20px; height:20px; }
.feed .ic::after { content:""; position:absolute; inset:0; border-radius:12px; border:2px solid currentColor; animation:ring 2.4s ease-out infinite; }
.feed .tx { font-size:.9rem; color:var(--ink); font-weight:600; line-height:1.35; }
.feed .tx small { display:block; color:var(--ink-2); font-weight:500; font-size:.78rem; }
.feed .sale .ic { background:linear-gradient(135deg,#10B981,#06B6D4); color:#10B981; }
.feed .low .ic { background:linear-gradient(135deg,#F59E0B,#EC4899); color:#F59E0B; }
.feed .order .ic { background:linear-gradient(135deg,#7C3AED,#2563EB); color:#7C3AED; }
.dbfile { font-family:ui-monospace,SFMono-Regular,Consolas,monospace; font-size:.82rem; padding:10px 14px; border-radius:12px;
  background:#0B1020; color:#A5F3FC; overflow-x:auto; white-space:nowrap; }
</style>"""

# Iconos SVG en línea (trazo), para no depender de emojis.
ICONS = {
    "pulse": '<path d="M3 12h4l2.5-6 4 12 2.5-6H21"/>',
    "chart": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    "box": '<path d="M21 8l-9-5-9 5 9 5 9-5zM3 8v8l9 5 9-5V8M12 13v8"/>',
    "cart": '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h7.6a2 2 0 0 0 2-1.5L22 7H6"/>',
    "users": '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0M17 4a4 4 0 0 1 0 8M22 21a7 7 0 0 0-4-6.3"/>',
    "spark": '<path d="M12 2l2.4 6.6L21 11l-6.6 2.4L12 20l-2.4-6.6L3 11l6.6-2.4z"/>',
    "doc": '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6M8 13h8M8 17h5"/>',
    "db": '<ellipse cx="12" cy="5" rx="8" ry="3"/><path d="M4 5v14c0 1.7 3.6 3 8 3s8-1.3 8-3V5M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>',
}


def icon(name: str, color: str = "currentColor") -> str:
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round">{ICONS[name]}</svg>')


def inject() -> None:
    """Aplica el CSS global y registra la plantilla de Plotly de la marca."""
    st.markdown(CSS, unsafe_allow_html=True)
    axis = dict(gridcolor=GRID, linecolor="#c2c2c2", zeroline=False, tickfont=dict(color=INK_2, size=12),
                title=dict(font=dict(color=INK_2, size=12)))
    pio.templates["pymepulse"] = go.layout.Template(layout=dict(
        font=dict(family="Plus Jakarta Sans, system-ui, sans-serif", color=INK, size=13), colorway=PALETTE,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", hovermode="closest",
        hoverlabel=dict(bgcolor="#fff", bordercolor="#E2E8F0", font=dict(color=INK, size=13)),
        margin=dict(l=8, r=8, t=16, b=8), xaxis=dict(axis, showgrid=False), yaxis=axis,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, font=dict(color=INK_2)),
        bargap=0.28, transition=dict(duration=500, easing="cubic-in-out")))
    pio.templates.default = "pymepulse"


def _esc(text) -> str:
    return html.escape(str(text))


def brand(name: str, tagline: str) -> None:
    st.sidebar.markdown(
        f'<div class="brand"><div class="logo">{icon("pulse", "#fff")}</div>'
        f'<div><div class="name">{_esc(name)}</div><div class="sub">{_esc(tagline)}</div></div></div>',
        unsafe_allow_html=True)


def side_card(html_body: str) -> None:
    st.sidebar.markdown(f'<div class="side-card">{html_body}</div>', unsafe_allow_html=True)


def _hero_image() -> str | None:
    for ext in ("jpg", "jpeg", "png", "webp"):
        path = ASSETS / f"hero.{ext}"
        if path.exists():
            mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
            return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode()}"
    return None


def hero(title_html: str, subtitle: str, badge: str = "", chips=()) -> None:
    """`title_html` admite <span class="grad">…</span> para el texto con degradado."""
    img = _hero_image()
    style = f"background-image:linear-gradient(120deg,rgba(11,16,32,.9),rgba(46,16,101,.55)),url({img});" if img else ""
    badge_html = f'<div class="badge"><span class="dot"></span>{_esc(badge)}</div>' if badge else ""
    chips_html = "".join(f'<span class="chip">{_esc(c)}</span>' for c in chips)
    st.markdown(
        f'<div class="hero{" img" if img else ""}" style="{style}">'
        '<div class="orb a"></div><div class="orb b"></div><div class="orb c"></div>'
        + "".join(f'<span class="star" style="left:{x}%;top:{y}%;animation-delay:{d}s"></span>'
                  for x, y, d in ((12, 18, 0), (28, 78, 1.2), (47, 12, .6), (63, 70, 2), (82, 40, 1.6), (91, 82, .3), (55, 45, 2.4)))
        + f'{badge_html}<h1>{title_html}</h1><p>{_esc(subtitle)}</p>'
        f'{f"<div class=chips>{chips_html}</div>" if chips else ""}</div>',
        unsafe_allow_html=True)


def ticker(items) -> None:
    """Cinta en movimiento. `items` son fragmentos HTML ya escapados."""
    if not items:
        return
    row = "".join(f'<div class="item">{it}</div>' for it in items)
    st.markdown(f'<div class="ticker"><div class="track">{row}{row}</div></div>', unsafe_allow_html=True)


def section(title: str, subtitle: str = "", eyebrow: str = "") -> None:
    eb = f'<div class="eyebrow">{_esc(eyebrow)}</div>' if eyebrow else ""
    sub = f"<p>{_esc(subtitle)}</p>" if subtitle else ""
    st.markdown(f'<div class="sec">{eb}<h2>{_esc(title)}</h2>{sub}<div class="bar"></div></div>', unsafe_allow_html=True)


def panel_title(title: str, subtitle: str = "") -> None:
    sub = f'<div class="panel-sub">{_esc(subtitle)}</div>' if subtitle else ""
    st.markdown(f'<div class="panel-title">{_esc(title)}</div>{sub}', unsafe_allow_html=True)


def kpi_row(items) -> None:
    """items: lista de (etiqueta, valor, subtítulo)."""
    cards = "".join(
        f'<div class="kpi" style="--c:{ACCENTS[i % len(ACCENTS)]};animation-delay:{i * 0.07}s">'
        f'<div class="lab">{_esc(lab)}</div><div class="val">{_esc(val)}</div><div class="sub">{_esc(sub)}</div></div>'
        for i, (lab, val, sub) in enumerate(items))
    st.markdown(f'<div class="grid">{cards}</div>', unsafe_allow_html=True)


def feature_card(i: int, ico: str, title: str, text: str) -> None:
    st.markdown(
        f'<div class="card" style="animation-delay:{i * 0.08}s">'
        f'<div class="ico" style="background:linear-gradient(135deg,{ACCENTS[i % 6]},{ACCENTS[(i + 1) % 6]})">{icon(ico, "#fff")}</div>'
        f'<h3>{_esc(title)}</h3><p>{_esc(text)}</p></div>', unsafe_allow_html=True)


FEED_ICONS = {"sale": "cart", "low": "box", "order": "spark"}


def activity_feed(items) -> None:
    """items: lista de (tipo, texto, detalle) con tipo en sale | low | order."""
    rows = "".join(
        f'<div class="it {k}" style="animation-delay:{i * 0.08}s"><div class="ic">{icon(FEED_ICONS[k], "#fff")}</div>'
        f'<div class="tx">{_esc(t)}<small>{_esc(s)}</small></div></div>' for i, (k, t, s) in enumerate(items))
    st.markdown(f'<div class="feed">{rows}</div>', unsafe_allow_html=True)


MUSIC = """<style>
body{margin:0;background:transparent;font-family:'Segoe UI',system-ui,sans-serif}
button{width:100%;display:flex;align-items:center;gap:10px;padding:10px 14px;border-radius:14px;cursor:pointer;
 background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14);color:#E2E8F0;font-weight:600;font-size:13px;transition:.25s}
button:hover{background:rgba(255,255,255,.15);transform:translateY(-1px)}
button.on{background:linear-gradient(120deg,#7C3AED,#2563EB);border-color:transparent;color:#fff}
.eq{display:flex;gap:2px;align-items:flex-end;height:14px}.eq i{width:3px;height:4px;background:currentColor;border-radius:2px}
.on .eq i{animation:eq .9s ease-in-out infinite}.on .eq i:nth-child(2){animation-delay:.2s}.on .eq i:nth-child(3){animation-delay:.4s}
.on .eq i:nth-child(4){animation-delay:.1s}@keyframes eq{0%,100%{height:4px}50%{height:14px}}
</style>
<button id="b"><span class="eq"><i></i><i></i><i></i><i></i></span><span id="l">Música ambiente: apagada</span></button>
<script>
// Música generada en el navegador con Web Audio (acordes suaves + campanitas). Sin archivos ni derechos de autor.
const C=[[220,277.18,329.63,415.3],[196,246.94,293.66,369.99],[174.61,220,261.63,329.63],[196,246.94,293.66,392]];
let ctx,out,timer,on=false,k=0;
function tone(f,t,d,v,type){const o=ctx.createOscillator(),g=ctx.createGain();o.type=type;o.frequency.value=f;
 g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+(type==='sine'?1.6:.02));
 g.gain.exponentialRampToValueAtTime(.0001,t+d);o.connect(g);g.connect(out);o.start(t);o.stop(t+d+.1);}
function step(){const t=ctx.currentTime,ch=C[k++%4];ch.forEach(f=>{tone(f,t,7,.035,'sine');tone(f/2,t,7,.02,'triangle');});
 for(let j=0;j<2;j++)tone(ch[Math.floor(Math.random()*4)]*2,t+1.5+Math.random()*3.5,2.5,.025,'sine');}
b.onclick=()=>{if(!ctx){ctx=new AudioContext();out=ctx.createBiquadFilter();out.type='lowpass';out.frequency.value=1500;
 const m=ctx.createGain();m.gain.value=.9;out.connect(m);m.connect(ctx.destination);}
 on=!on;if(on){ctx.resume();step();timer=setInterval(step,6000);}else{clearInterval(timer);ctx.suspend();}
 b.className=on?'on':'';l.textContent='Música ambiente: '+(on?'sonando':'apagada');};
</script>"""


def music_player() -> None:
    st.sidebar.iframe(MUSIC, height=50)


def feature_cards(items) -> None:
    """items: lista de (icono, título, descripción)."""
    cards = "".join(
        f'<div class="card" style="animation-delay:{i * 0.08}s">'
        f'<div class="ico" style="background:linear-gradient(135deg,{ACCENTS[i % 6]},{ACCENTS[(i + 1) % 6]})">{icon(ico, "#fff")}</div>'
        f'<h3>{_esc(t)}</h3><p>{_esc(d)}</p></div>'
        for i, (ico, t, d) in enumerate(items))
    st.markdown(f'<div class="grid">{cards}</div>', unsafe_allow_html=True)


def receipt(title: str, meta: str, lines, total: str) -> None:
    """lines: lista de (producto, cantidad, subtotal ya formateado)."""
    rows = "".join(
        f'<div class="row" style="animation-delay:{i * 0.04}s"><span>{_esc(p)} <span class="q">× {q}</span></span>'
        f'<span>{_esc(s)}</span></div>' for i, (p, q, s) in enumerate(lines))
    st.markdown(
        f'<div class="receipt"><h4>{_esc(title)}</h4><div class="meta">{_esc(meta)}</div>{rows}'
        f'<div class="total"><span>Total</span><span>{_esc(total)}</span></div></div>',
        unsafe_allow_html=True)


def empty_state(title: str, text: str) -> None:
    st.markdown(f'<div class="empty"><b>{_esc(title)}</b>{_esc(text)}</div>', unsafe_allow_html=True)


def code_line(text: str) -> None:
    st.markdown(f'<div class="dbfile">{_esc(text)}</div>', unsafe_allow_html=True)
