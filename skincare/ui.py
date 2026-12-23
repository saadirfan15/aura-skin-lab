"""Look & feel: global CSS plus small functions that build HTML pieces."""

import html as _html
import math
import re

import streamlit as st

# ---------------------------------------------------------------- icons (stroke SVG paths)
ICONS = {
    "drop": "M12 2.7c3.6 4.4 6.5 8 6.5 11.3a6.5 6.5 0 0 1-13 0c0-3.3 2.9-6.9 6.5-11.3z",
    "scan": "M3 7V5a2 2 0 0 1 2-2h2M17 3h2a2 2 0 0 1 2 2v2M21 17v2a2 2 0 0 1-2 2h-2M7 21H5a2 2 0 0 1-2-2v-2M8 14s1.5 2 4 2 4-2 4-2M9 9h.01M15 9h.01",
    "chat": "M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z",
    "routine": "M8 2v4M16 2v4M3 10h18M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zM9 16l2 2 4-4",
    "flask": "M9 3h6M10 3v6L4.5 18.5A2 2 0 0 0 6.2 21.5h11.6a2 2 0 0 0 1.7-3L14 9V3M7 15h10",
    "user": "M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2M12 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8z",
    "check": "M20 6 9 17l-5-5",
    "plus": "M12 5v14M5 12h14",
    "minus": "M5 12h14",
    "alert": "M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0zM12 9v4M12 17h.01",
    "bulb": "M9 18h6M10 22h4M12 2a7 7 0 0 0-4 12.7V17h8v-2.3A7 7 0 0 0 12 2z",
    "star": "M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z",
    "shield": "M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z",
    "sun": "M12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10zM12 1v2M12 21v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M1 12h2M21 12h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4",
    "moon": "M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z",
    "calendar": "M3 10h18M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zM8 2v4M16 2v4",
}


def icon(name: str, size: int = 18) -> str:
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="{ICONS[name]}"/></svg>')


def esc(text) -> str:
    """Escape text for HTML (and $ so Streamlit doesn't read it as LaTeX)."""
    return _html.escape(str(text if text is not None else "")).replace("$", "&#36;")


def html(markup: str) -> None:
    """Render an HTML snippet. Newlines are removed so markdown leaves it alone."""
    st.markdown(re.sub(r"\s*\n\s*", " ", markup).strip(), unsafe_allow_html=True)


def tone(value: int) -> str:
    return "good" if value >= 70 else "warn" if value >= 50 else "bad"


# ---------------------------------------------------------------- components

def chip(text, kind: str = "") -> str:
    return f'<span class="chip {kind}">{text}</span>'


def ring(value, label="Skin score", size=168) -> str:
    r = 70
    c = 2 * math.pi * r
    v = max(0, min(100, int(value or 0)))
    offset = c * (1 - v / 100)
    shown = "—" if value is None else v
    return f"""
    <div class="ring" style="width:{size}px;height:{size}px">
      <svg viewBox="0 0 160 160"><defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0%" stop-color="#e3b39c"/><stop offset="100%" stop-color="#b8664d"/></linearGradient></defs>
        <circle cx="80" cy="80" r="{r}" fill="none" stroke="#efe7de" stroke-width="10"/>
        <circle class="ring-bar" cx="80" cy="80" r="{r}" fill="none" stroke="url(#rg)" stroke-width="10"
          stroke-linecap="round" stroke-dasharray="{c:.1f}" stroke-dashoffset="{offset:.1f}"/></svg>
      <div class="ring-label"><div><div class="ring-value" style="font-size:{size * 0.29:.0f}px">{shown}</div>
        <div class="ring-sub">{esc(label)}</div></div></div>
    </div>"""


def progress(pct: float, kind: str = "") -> str:
    return f'<div class="progress"><span class="{kind}" style="width:{max(0, min(100, pct)):.0f}%"></span></div>'


def empty(icon_name: str, title: str, text: str) -> str:
    return f"""<div class="empty"><div class="empty-icon">{icon(icon_name, 24)}</div>
      <h4>{esc(title)}</h4><p>{esc(text)}</p></div>"""


def pill_row(icon_name: str, title: str, text: str = "", kind: str = "") -> str:
    body = f"<strong>{esc(title)}</strong>" + (f"<span>{esc(text)}</span>" if text else "")
    return f'<div class="ing-pill {kind}"><i>{icon(icon_name, 16)}</i><div>{body}</div></div>'


def page_head(eyebrow: str, title_html: str, text: str = "") -> None:
    html(f"""<div class="page-head"><div class="eyebrow">{esc(eyebrow)}</div>
      <h1 class="display">{title_html}</h1>{f"<p>{esc(text)}</p>" if text else ""}</div>""")


def sparkline(scores: list) -> str:
    if len(scores) < 2:
        return ""
    w, h, pad = 300, 80, 8
    lo, hi = min(scores) - 5, max(scores) + 5
    pts = [(pad + i * (w - 2 * pad) / (len(scores) - 1), h - pad - (s - lo) / ((hi - lo) or 1) * (h - 2 * pad))
           for i, s in enumerate(scores)]
    d = " ".join(f"{'L' if i else 'M'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#fff" stroke="#b8664d" stroke-width="2"/>' for x, y in pts)
    return f"""<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" style="width:100%;height:80px">
      <defs><linearGradient id="spk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d99a7f" stop-opacity=".35"/>
      <stop offset="1" stop-color="#d99a7f" stop-opacity="0"/></linearGradient></defs>
      <path d="{d} L{pts[-1][0]:.1f},{h} L{pts[0][0]:.1f},{h} Z" fill="url(#spk)"/>
      <path d="{d}" fill="none" stroke="#b8664d" stroke-width="2.2" stroke-linecap="round"/>{dots}</svg>"""


# ---------------------------------------------------------------- global CSS

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..600;1,9..144,300..600&family=Manrope:wght@400;500;600;700;800&family=Noto+Nastaliq+Urdu:wght@400;600&display=swap');

:root {
  --bg:#f6f1eb; --bg-deep:#efe7de; --surface:#fff; --surface-2:#fbf8f4; --ink:#1e1915; --ink-2:#4a413a;
  --muted:#8a7f75; --line:#e9e1d7; --line-2:#dfd5c9; --accent:#b8664d; --accent-2:#d99a7f; --accent-soft:#f5e3da;
  --espresso:#2a201b; --good:#5f8f6e; --good-soft:#e3efe6; --warn:#c98a3c; --warn-soft:#f8ecd9;
  --bad:#c0544a; --bad-soft:#f7e0dc; --info:#6b7fa6; --info-soft:#e5eaf4;
}
html, body, [class*="css"], .stApp, button, input, textarea, select { font-family: 'Manrope', system-ui, sans-serif; }
.stApp { background: radial-gradient(900px 500px at 85% -10%, rgba(217,154,127,.16), transparent 60%), var(--bg); }
#MainMenu, footer, [data-testid="stAppDeployButton"], [data-testid="stDecoration"] { display: none !important; }
/* button that brings the sidebar back after it is closed */
[data-testid="stExpandSidebarButton"] {
  background: var(--espresso) !important; border-radius: 12px !important; width: 40px; height: 40px;
  box-shadow: 0 8px 20px -8px rgba(42,32,27,.5); margin: 6px 0 0 6px;
}
[data-testid="stExpandSidebarButton"] span { color: var(--accent-2) !important; }
[data-testid="stExpandSidebarButton"]:hover { background: #000 !important; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1240px; }
h1, h2, h3, h4 { font-family: 'Manrope', sans-serif; letter-spacing: -.01em; }

/* sidebar */
[data-testid="stSidebar"] { background: #fbf8f4; border-right: 1px solid var(--line); }
[data-testid="stSidebar"] [role="radiogroup"] { gap: 4px; }
[data-testid="stSidebar"] [role="radiogroup"] label {
  padding: 10px 12px; border-radius: 12px; margin: 0; width: 100%; transition: background .2s;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover { background: var(--bg-deep); }
[data-testid="stSidebar"] [data-testid="stRadioOption"] { width: 100%; }
[data-testid="stRadioOption"] > div > div:not([data-testid="stMarkdownContainer"]) { display: none; }
[data-testid="stSidebar"] [role="radiogroup"] label p { font-weight: 600; font-size: 15px; color: var(--ink-2); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) { background: var(--espresso); box-shadow: 0 8px 24px -8px rgba(42,32,27,.35); }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p { color: #fff; }
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) span[data-testid="stIconMaterial"] { color: var(--accent-2); }

/* typography helpers */
.display { font-family: 'Fraunces', Georgia, serif !important; font-weight: 400 !important; letter-spacing: -.02em; }
.display em { font-style: italic; color: var(--accent); }
.eyebrow { font-size: 11.5px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.muted { color: var(--muted); }
.page-head { margin-bottom: 18px; }
.page-head h1 { font-size: clamp(30px, 3.4vw, 42px) !important; line-height: 1.1 !important; margin: 6px 0 0 !important; padding: 0 !important; }
.page-head p { color: var(--muted); max-width: 620px; margin-top: 10px; }

/* cards = containers whose key starts with card_ or dark_ */
[class*="st-key-card"], [class*="st-key-dark"] {
  background: var(--surface); border: 1px solid var(--line); border-radius: 24px; padding: 24px;
  box-shadow: 0 1px 2px rgba(42,32,27,.05);
}
[class*="st-key-dark"] {
  background: radial-gradient(120% 140% at 100% 0%, #4a372d 0%, var(--espresso) 55%); color: #f4ece5;
  border-color: transparent; box-shadow: 0 24px 60px -20px rgba(42,32,27,.35);
}
[class*="st-key-dark"] p, [class*="st-key-dark"] h1, [class*="st-key-dark"] h2 { color: #f4ece5; }
[class*="st-key-dark"] .eyebrow { color: #bfae9f; }
.card-h { display:flex; justify-content:space-between; align-items:center; gap:10px; font-weight:700; font-size:16px; margin-bottom:12px; }

/* buttons */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
  border-radius: 999px; font-weight: 700; padding: .55rem 1.2rem; border: 1px solid var(--line-2);
  transition: all .2s ease;
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
  background: var(--accent); border-color: var(--accent); box-shadow: 0 8px 20px -8px rgba(184,102,77,.6);
}
.stButton > button[kind="primary"]:hover { background: #a5573f; border-color: #a5573f; }
[class*="st-key-dark"] .stButton > button[kind="secondary"] { background: rgba(255,255,255,.12); color: #fff; border-color: rgba(255,255,255,.2); }

/* inputs */
.stTextInput input, .stTextArea textarea { border-radius: 12px !important; }
[data-testid="stFileUploaderDropzone"] { border-radius: 20px; background: var(--surface-2); border: 1.5px dashed var(--line-2); }
[data-testid="stImage"] img { border-radius: 20px; }

/* chips */
.chip { display:inline-flex; align-items:center; gap:6px; padding:5px 12px; border-radius:999px; font-size:12.5px;
  font-weight:700; background:var(--bg-deep); color:var(--ink-2); white-space:nowrap; margin:0 6px 6px 0; }
.chip.good { background:var(--good-soft); color:var(--good); } .chip.warn { background:var(--warn-soft); color:#9a6420; }
.chip.bad { background:var(--bad-soft); color:var(--bad); } .chip.info { background:var(--info-soft); color:var(--info); }
.chip.accent { background:var(--accent-soft); color:var(--accent); } .chip.glass { background:rgba(255,255,255,.1); color:#f4ece5; }

/* score ring */
.ring { position:relative; margin:0 auto; }
.ring svg { width:100%; height:100%; transform:rotate(-90deg); }
.ring-bar { animation: ringIn 1.4s cubic-bezier(.2,.8,.2,1); }
@keyframes ringIn { from { stroke-dashoffset: 440; } }
.ring-label { position:absolute; inset:0; display:grid; place-items:center; text-align:center; }
.ring-value { font-family:'Fraunces', serif; line-height:1; color:var(--ink); }
.ring-sub { font-size:10.5px; letter-spacing:.16em; text-transform:uppercase; color:var(--muted); margin-top:4px; }
.center { text-align:center; }

/* hero */
.hero-title { font-family:'Fraunces', serif; font-weight:400; font-size:clamp(32px,3.6vw,46px); line-height:1.06; margin:12px 0 10px; color:#f4ece5; }
.hero-title em { color: var(--accent-2); }
.hero-text { color:#cdbdaf; max-width:460px; margin-bottom:18px; }

/* quick actions */
.qa { display:flex; gap:14px; align-items:center; }
.qa-icon { width:44px; height:44px; border-radius:14px; display:grid; place-items:center; background:var(--accent-soft); color:var(--accent); flex:none; }
.qa h4 { margin:0 !important; padding:0 !important; font-size:15px !important; }
.qa p { margin:0; font-size:13px; color:var(--muted); }

/* misc blocks */
.progress { height:6px; border-radius:99px; background:var(--bg-deep); overflow:hidden; margin:6px 0 2px; }
.progress > span { display:block; height:100%; border-radius:99px; background:linear-gradient(90deg,var(--accent-2),var(--accent)); }
.progress > span.good { background:linear-gradient(90deg,#9cc1a6,var(--good)); }
.progress > span.warn { background:linear-gradient(90deg,#e8c38d,var(--warn)); }
.progress > span.bad { background:linear-gradient(90deg,#e59a90,var(--bad)); }
.empty { display:flex; flex-direction:column; align-items:center; text-align:center; gap:8px; padding:26px 12px; color:var(--muted); }
.empty-icon { width:56px; height:56px; border-radius:18px; display:grid; place-items:center; background:var(--bg-deep); color:var(--accent); }
.empty h4 { color:var(--ink) !important; margin:4px 0 0 !important; padding:0 !important; font-size:16px !important; }
.empty p { margin:0; max-width:360px; font-size:14px; }

.metrics { display:grid; grid-template-columns:repeat(auto-fill,minmax(150px,1fr)); gap:12px; }
.metric { padding:14px 16px; border-radius:16px; background:var(--surface-2); border:1px solid var(--line); }
.metric-head { display:flex; justify-content:space-between; align-items:baseline; gap:8px; }
.metric-name { font-weight:700; font-size:13px; color:var(--ink-2); }
.metric-val { font-family:'Fraunces', serif; font-size:24px; }

.concern { display:flex; gap:12px; padding:14px; border-radius:16px; border:1px solid var(--line); margin-bottom:10px; background:#fff; }
.dot { width:10px; height:10px; border-radius:50%; margin-top:7px; flex:none; }
.concern b { font-size:14.5px; } .concern p { margin:4px 0 0; font-size:13.5px; color:var(--ink-2); }

.ing-pill { display:flex; gap:12px; padding:11px 14px; border-radius:14px; background:var(--surface-2); border:1px solid var(--line); margin-bottom:8px; }
.ing-pill i { color:var(--accent); margin-top:2px; } .ing-pill.good { background:var(--good-soft); border-color:transparent; } .ing-pill.good i { color:var(--good); }
.ing-pill.bad i { color:var(--bad); }
.ing-pill strong { display:block; font-size:14px; } .ing-pill span { font-size:12.5px; color:var(--muted); }

.reco { display:flex; gap:14px; padding:13px 0; border-bottom:1px solid var(--line); }
.reco:last-child { border-bottom:0; }
.reco-num { width:30px; height:30px; border-radius:10px; background:var(--espresso); color:#fff; display:grid; place-items:center; font-weight:800; font-size:13px; flex:none; }
.reco p { margin:3px 0 0; font-size:13.5px; color:var(--ink-2); }

.alert { display:flex; gap:12px; padding:15px 18px; border-radius:16px; background:var(--bad-soft); color:#7a2f28; margin-bottom:14px; }
.alert.warn { background:var(--warn-soft); color:#7a4f1a; }
.alert ul { margin:6px 0 0; padding-left:18px; } .alert li { font-size:13.5px; }

.t-step { display:grid; grid-template-columns:44px 1fr; gap:14px; position:relative; margin-bottom:12px; }
.t-step:not(:last-child)::before { content:""; position:absolute; left:21px; top:46px; bottom:-12px; width:2px; background:var(--line); }
.t-num { width:44px; height:44px; border-radius:15px; background:#fff; border:1px solid var(--line-2); display:grid; place-items:center; font-family:'Fraunces',serif; font-size:19px; z-index:1; }
.t-card { padding:15px 18px; border-radius:18px; background:#fff; border:1px solid var(--line); }
.t-card .ptype { color:var(--accent); font-weight:700; font-size:13px; }
.t-card p { margin:7px 0 0; font-size:13.5px; color:var(--ink-2); }
.t-card .pick { margin-top:8px; font-size:12.5px; color:var(--muted); display:flex; gap:6px; align-items:center; }
.t-card .pick svg { color:#c9a26b; }
.phase { display:flex; gap:14px; padding:11px 0; border-bottom:1px solid var(--line); font-size:13.5px; }
.phase:last-child { border-bottom:0; } .phase b { color:var(--accent); min-width:86px; }

.ing-table { width:100%; border-collapse:collapse; font-size:13.5px; }
.ing-table th { text-align:left; font-size:11px; letter-spacing:.12em; text-transform:uppercase; color:var(--muted); padding:10px; border-bottom:1px solid var(--line); }
.ing-table td { padding:11px 10px; border-bottom:1px solid var(--line); vertical-align:top; }
.ing-table tr:last-child td { border-bottom:0; } .ing-table td:first-child { font-weight:700; }
.como { display:inline-flex; gap:3px; } .como i { width:7px; height:7px; border-radius:2px; background:var(--line-2); } .como i.on { background:var(--warn); }

.history { display:flex; align-items:center; gap:12px; padding:10px 0; border-bottom:1px solid var(--line); }
.history:last-child { border-bottom:0; }
.history img { width:44px; height:44px; border-radius:12px; object-fit:cover; }
.history .score { margin-left:auto; font-family:'Fraunces',serif; font-size:24px; }

.brand { display:flex; align-items:center; gap:12px; margin:4px 0 18px; }
.brand-mark { width:42px; height:42px; border-radius:13px; display:grid; place-items:center; background:linear-gradient(145deg,#3b2e27,var(--espresso)); color:var(--accent-2); }
.brand-name { font-family:'Fraunces',serif; font-size:22px; line-height:1; }
.brand-sub { font-size:10.5px; letter-spacing:.2em; text-transform:uppercase; color:var(--muted); margin-top:4px; }
.status { display:flex; align-items:center; gap:8px; padding:10px 12px; border-radius:12px; background:#fff; border:1px solid var(--line); font-size:12.5px; }
.status i { width:8px; height:8px; border-radius:50%; background:var(--good); box-shadow:0 0 0 3px var(--good-soft); }
.status.demo i { background:var(--warn); box-shadow:0 0 0 3px var(--warn-soft); }
.disclaimer { font-size:12px; color:var(--muted); text-align:center; margin-top:26px; }

/* chat */
[data-testid="stChatMessage"] { background:#fff; border:1px solid var(--line); border-radius:18px; padding:14px 16px; }
[data-testid="stChatInput"] textarea { font-size:15px; }
[data-testid="stChatInput"] > div { border-radius:20px; }

/* urdu script */
.urdu [data-testid="stMarkdownContainer"], .urdu-text { font-family:'Noto Nastaliq Urdu', serif; direction:rtl; text-align:right; line-height:2.1; }


</style>
"""


def inject_css() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
