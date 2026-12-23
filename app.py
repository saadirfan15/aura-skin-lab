"""Aura Skin Lab — an AI skincare agent built with Python, Streamlit and Claude.

Run with:  streamlit run app.py
"""

import base64
import io
from datetime import date, datetime, timedelta

import streamlit as st
from dotenv import load_dotenv
from PIL import Image

load_dotenv()  # read ANTHROPIC_API_KEY from .env before the agent is used

from skincare import agent, demo, storage  # noqa: E402
from skincare.ui import (  # noqa: E402
    chip, empty, esc, html, icon, inject_css, page_head, pill_row, progress, ring, sparkline, tone,
)

st.set_page_config(page_title="Aura Skin Lab — AI Skincare", page_icon="💧", layout="wide",
                   initial_sidebar_state="auto")
inject_css()

DEMO = not agent.has_credentials()

# ---------------------------------------------------------------- app state
if "data" not in st.session_state:
    st.session_state.data = storage.load()
data = st.session_state.data


def save():
    storage.save(data)


def latest_scan():
    return data["scans"][0] if data["scans"] else None


def urdu() -> bool:
    return data["language"] == "اردو"


def ai(text) -> str:
    """HTML for AI-written text (right-to-left when the language is Urdu script)."""
    return f'<span class="urdu-text">{esc(text)}</span>' if urdu() else esc(text)


def cap(text) -> str:
    return str(text or "").capitalize()


def fmt_date(iso: str) -> str:
    return datetime.fromisoformat(iso).strftime("%d %b %Y")


def thumbnail(b64_jpeg: str, size: int = 160) -> str:
    img = Image.open(io.BytesIO(base64.b64decode(b64_jpeg)))
    img.thumbnail((size, size))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=72)
    return base64.b64encode(buf.getvalue()).decode()


# ---------------------------------------------------------------- navigation
PAGES = {
    "home": ":material/home: Overview",
    "scan": ":material/center_focus_strong: Skin Scan",
    "chat": ":material/forum: AI Consultant",
    "routine": ":material/event_available: Routine Lab",
    "ingredients": ":material/science: Ingredient Lab",
    "profile": ":material/person: Skin Profile",
}
if "page" not in st.session_state:  # allow links like ?page=scan
    st.session_state.page = st.query_params.get("page") if st.query_params.get("page") in PAGES else "home"


def go(page: str, prompt: str | None = None):
    """Button callback: switch page (and optionally queue a chat message)."""
    st.session_state.page = page
    if prompt:
        st.session_state.pending_prompt = prompt


with st.sidebar:
    html(f"""<div class="brand"><div class="brand-mark">{icon("drop", 22)}</div>
      <div><div class="brand-name">Aura</div><div class="brand-sub">Skin Lab · AI</div></div></div>""")
    st.radio("Menu", list(PAGES), key="page", format_func=PAGES.get, label_visibility="collapsed")
    st.write("")
    languages = list(agent.LANGUAGE_RULES)
    chosen = st.selectbox("AI language", languages, index=languages.index(data["language"]))
    if chosen != data["language"]:
        data["language"] = chosen
        save()
    status = "Demo mode · add API key" if DEMO else "AI online · Claude"
    html(f'<div class="status {"demo" if DEMO else ""}"><i></i>{status}</div>')
    if DEMO and data["language"] != "English":
        st.caption("Demo mode: only the chat sample is in this language. Scan, routine and ingredient samples "
                   "are in English. With an API key, every answer follows the selected language.")


# ================================================================ HOME
def streak_days() -> int:
    routine = data["routine"]
    if not routine:
        return 0

    def complete(day: date) -> bool:
        d = data["checks"].get(day.isoformat(), {})
        return len(d.get("am", [])) >= len(routine["morning"]) and len(d.get("pm", [])) >= len(routine["evening"])

    day = date.today()
    if not complete(day):
        day -= timedelta(days=1)
    count = 0
    while complete(day):
        count += 1
        day -= timedelta(days=1)
    return count


def toggle_check(tab: str, index: int):
    today = date.today().isoformat()
    day = data["checks"].setdefault(today, {"am": [], "pm": []})
    items = day.setdefault(tab, [])
    if index in items:
        items.remove(index)
    else:
        items.append(index)
    for old in sorted(data["checks"])[:-60]:  # keep the last 60 days only
        del data["checks"][old]
    save()


def page_home():
    profile, scan = data["profile"], latest_scan()
    hour = datetime.now().hour
    greeting = "Good morning" if hour < 12 else "Good afternoon" if hour < 17 else "Good evening"
    name = f", {profile['name'].split()[0]}" if profile and profile.get("name") else ""

    left, right = st.columns([1.45, 1], gap="medium")
    with left.container(key="dark_hero"):
        html(f"""<div class="eyebrow">{esc(greeting + name)}</div>
          <div class="hero-title">Your skin, <em>understood</em> by AI.</div>
          <div class="hero-text">Scan your skin, get a dermatologist-grade routine and check any product,
          all personalised to you.</div>""")
        with st.container(horizontal=True):
            st.button("Start skin scan", icon=":material/center_focus_strong:", type="primary",
                      on_click=go, args=("scan",))
            st.button("Ask Aura", icon=":material/forum:", on_click=go, args=("chat",))

    with right.container(key="card_score"):
        html('<div class="eyebrow center">Latest skin score</div>')
        html(ring(scan["overall_score"] if scan else None))
        if scan:
            prev = data["scans"][1] if len(data["scans"]) > 1 else None
            chips = chip(f"{cap(scan['skin_type'])} skin")
            if prev:
                delta = scan["overall_score"] - prev["overall_score"]
                chips += chip(f"{delta:+d} since last scan", "good" if delta >= 0 else "bad")
            html(f'<div class="center" style="margin-top:12px">{chips}</div>'
                 f'<div class="center muted" style="font-size:13px">Scanned {fmt_date(scan["date"])}</div>')
        else:
            html('<p class="center muted" style="font-size:13.5px;margin-top:12px">Take your first scan to see '
                 'your skin score and 8 detailed metrics.</p>')

    # quick actions
    st.write("")
    actions = [("scan", "scan", "Skin scan", "AI photo analysis"), ("chat", "chat", "Consult Aura", "Ask anything"),
               ("routine", "routine", "Routine lab", "AM · PM · weekly"), ("ingredients", "flask", "Check product", "Is it right for you?")]
    for col, (page, ic, title, sub) in zip(st.columns(4), actions):
        with col.container(key=f"card_qa_{page}"):
            html(f'<div class="qa"><div class="qa-icon">{icon(ic, 22)}</div><div><h4>{title}</h4><p>{sub}</p></div></div>')
            st.button("Open", key=f"qa_{page}", on_click=go, args=(page,), type="tertiary", icon=":material/arrow_forward:")

    # routine checklist + profile
    st.write("")
    left, right = st.columns([2, 1], gap="medium")
    with left.container(key="card_today"):
        routine = data["routine"]
        if not routine:
            html(empty("routine", "No routine yet",
                       "Let Aura design a morning and evening routine around your skin, budget and goals."))
            st.button("Build my routine", type="primary", on_click=go, args=("routine",), icon=":material/auto_awesome:")
        else:
            today = date.today()
            html(f'<div class="eyebrow">Today · {today.strftime("%A %d %b")}</div>'
                 f'<h3 class="display" style="font-size:24px;margin:4px 0 8px;padding:0">{esc(routine["title"])}</h3>')
            default_tab = "Morning" if datetime.now().hour < 15 else "Evening"
            tab_name = st.segmented_control("Time", ["Morning", "Evening"], default=default_tab,
                                            key="home_tab", label_visibility="collapsed") or default_tab
            tab = "am" if tab_name == "Morning" else "pm"
            steps = routine["morning"] if tab == "am" else routine["evening"]
            done = data["checks"].get(today.isoformat(), {}).get(tab, [])
            pct = len(done) / len(steps) * 100 if steps else 0
            html(f'<div style="display:flex;align-items:center;gap:12px;margin:4px 0 10px">'
                 f'<div style="flex:1">{progress(pct)}</div><b style="font-size:13px">{len(done)}/{len(steps)}</b>'
                 f'{chip("🔥 " + str(streak_days()) + "-day streak", "accent")}</div>')
            for i, s in enumerate(steps):
                st.checkbox(f"**{s['step']}** · {s['product_type']}", value=i in done,
                            key=f"chk_{today}_{tab}_{i}", on_change=toggle_check, args=(tab, i))

    with right.container(key="card_profile"):
        html('<div class="card-h">Skin profile</div>')
        if profile:
            rows = [("Skin type", cap(profile.get("skin_type"))), ("Age", profile.get("age")),
                    ("Sensitivity", cap(profile.get("sensitivity"))), ("Climate", cap(profile.get("climate")))]
            html("".join(f'<div style="display:flex;justify-content:space-between;padding:6px 0;font-size:14px">'
                         f'<span class="muted">{k}</span><b>{esc(v or "—")}</b></div>' for k, v in rows))
            html('<div style="margin-top:10px">' + "".join(chip(esc(c), "accent") for c in profile.get("concerns", [])) + "</div>")
            st.button("Edit profile", on_click=go, args=("profile",), type="tertiary", icon=":material/edit:")
        else:
            html(empty("user", "Tell Aura about you", "A 1-minute profile makes every recommendation more accurate."))
            st.button("Create profile", type="primary", on_click=go, args=("profile",))

    # progress + hero ingredients
    st.write("")
    left, right = st.columns(2, gap="medium")
    with left.container(key="card_progress"):
        n = len(data["scans"])
        html(f'<div class="card-h">Progress <span class="muted" style="font-size:13px;font-weight:500">{n} scan{"s" if n != 1 else ""}</span></div>')
        if data["scans"]:
            html(sparkline([s["overall_score"] for s in reversed(data["scans"][:10])]))
            rows = ""
            for s in data["scans"][:4]:
                img = f'<img src="data:image/jpeg;base64,{s["thumb"]}">' if s.get("thumb") else ""
                rows += (f'<div class="history">{img}<div><b style="font-size:14px">{cap(s["skin_type"])} skin</b>'
                         f'<div class="muted" style="font-size:12.5px">{fmt_date(s["date"])}</div></div>'
                         f'<span class="score">{s["overall_score"]}</span></div>')
            html(rows)
        else:
            html(empty("calendar", "Track your skin over time", "Scan every 2 weeks under similar lighting to watch your progress."))
    with right.container(key="card_heroes"):
        html('<div class="card-h">Your hero ingredients</div>')
        if scan:
            html("".join(pill_row("plus", h["name"], h["why"]) for h in scan["hero_ingredients"]))
        else:
            html(empty("flask", "Discover what your skin needs", "After a scan, Aura lists the ingredients that will help you most."))

    html('<p class="disclaimer">Aura gives educational skincare guidance, not a medical diagnosis. '
         'See a dermatologist for persistent or worrying skin conditions.</p>')


# ================================================================ SKIN SCAN
METRIC_LABELS = {"hydration": "Hydration", "oil_balance": "Oil balance", "texture": "Texture", "pores": "Pores",
                 "redness": "Calmness", "pigmentation": "Even tone", "clarity": "Clarity", "firmness": "Firmness"}
SEVERITY = {"mild": "good", "moderate": "warn", "significant": "bad"}


def render_scan_result(r: dict):
    if not r["is_face_visible"]:
        with st.container(key="card_noface"):
            html(empty("alert", "We couldn't see skin clearly", r["headline"]))
        return

    with st.container(key="card_scan_head"):
        c1, c2 = st.columns([1, 2.4], vertical_alignment="center")
        with c1:
            html(ring(r["overall_score"], "Score", 140))
        with c2:
            chips = chip(f"{cap(r['skin_type'])} skin", "accent") + chip(f"{cap(r['skin_type_confidence'])} confidence")
            if r["estimated_skin_age_range"] != "unknown":
                chips += chip(f"Skin age {esc(r['estimated_skin_age_range'])}", "info")
            chips += chip(f"Photo: {r['image_quality']}", "good" if r["image_quality"] == "good" else "warn")
            note = f'<p class="muted" style="font-size:13px;margin:8px 0 0">{ai(r["image_quality_note"])}</p>' if r["image_quality_note"] else ""
            html(f'<div>{chips}</div><p class="display" style="font-size:21px;line-height:1.35;margin:4px 0 0">{ai(r["headline"])}</p>{note}')

    if r["see_dermatologist"]:
        html(f'<div class="alert">{icon("alert", 20)}<div><b>We recommend seeing a dermatologist</b><br>{ai(r["dermatologist_reason"])}</div></div>')

    with st.container(key="card_metrics"):
        cells = "".join(
            f'<div class="metric"><div class="metric-head"><span class="metric-name">{METRIC_LABELS.get(k, k)}</span>'
            f'<span class="metric-val">{v}</span></div>{progress(v, tone(v))}</div>'
            for k, v in r["metrics"].items())
        html(f'<div class="card-h">Skin metrics <span class="muted" style="font-size:13px;font-weight:500">Higher is healthier</span></div>'
             f'<div class="metrics">{cells}</div>')

    c1, c2 = st.columns(2, gap="medium")
    with c1.container(key="card_concerns"):
        items = "".join(
            f'<div class="concern"><span class="dot" style="background:var(--{SEVERITY[c["severity"]]})"></span><div>'
            f'<b>{ai(c["name"])}</b> {chip(c["severity"], SEVERITY[c["severity"]])}'
            f'<div class="muted" style="font-size:12.5px">{ai(c["area"])}</div><p>{ai(c["explanation"])}</p></div></div>'
            for c in r["concerns"]) or '<p class="muted">No notable concerns. Beautiful!</p>'
        html(f'<div class="card-h">What we see</div>{items}')
    with c2.container(key="card_strengths"):
        strengths = "".join(pill_row("check", s, kind="good") for s in r["strengths"])
        good = "".join(pill_row("plus", h["name"], h["why"], "good") for h in r["hero_ingredients"])
        bad = "".join(pill_row("minus", h["name"], h["why"], "bad") for h in r["ingredients_to_avoid"])
        html(f'<div class="card-h">Strengths</div>{strengths}<div class="card-h" style="margin-top:18px">Ingredients</div>{good}{bad}')

    with st.container(key="card_plan"):
        prio = {"high": "accent", "medium": "info", "low": ""}
        recos = "".join(
            f'<div class="reco"><span class="reco-num">{i}</span><div><b>{ai(x["title"])}</b> '
            f'{chip(x["priority"] + " priority", prio[x["priority"]]) if x["priority"] != "low" else ""}'
            f'<p>{ai(x["detail"])}</p></div></div>'
            for i, x in enumerate(r["recommendations"], 1))
        html(f'<div class="card-h">Your action plan</div>{recos}')
        with st.container(horizontal=True):
            st.button("Build routine from this scan", type="primary", icon=":material/event_available:",
                      on_click=go, args=("routine",))
            st.button("Discuss with Aura", icon=":material/forum:", on_click=go,
                      args=("chat", "I just did a skin scan. Can you explain my results and what I should focus on first?"))


def page_scan():
    page_head("AI Skin Scan", "See your skin the way a <em>dermatologist</em> does.",
              "Upload a clear, makeup-free selfie. Aura measures hydration, oil, texture, pores, tone and more, "
              "then tells you exactly what to do.")
    left, right = st.columns([1, 1.55], gap="large")

    with left.container(key="card_upload"):
        upload_tab, camera_tab = st.tabs([":material/upload: Upload", ":material/photo_camera: Camera"])
        with upload_tab:
            uploaded = st.file_uploader("Skin photo", type=["jpg", "jpeg", "png", "webp"], label_visibility="collapsed")
        with camera_tab:
            snapped = st.camera_input("Take a photo", label_visibility="collapsed")
        photo = snapped or uploaded
        if photo:
            st.image(photo, width="stretch")
        note = st.text_input("Note (optional)", placeholder="e.g. breakouts on my chin lately")
        analyse = st.button("Analyse my skin", type="primary", icon=":material/auto_awesome:",
                            disabled=photo is None, width="stretch")
        html("".join(pill_row(ic, t) for ic, t in [
            ("sun", "Natural daylight, facing a window"), ("drop", "Clean face, no makeup or filters"),
            ("scan", "Whole face in frame and in focus"), ("shield", "Photos are never saved on the server")]))

    with right:
        if analyse and photo:
            try:
                with st.spinner("Aura is studying your skin: checking light, mapping zones, measuring 8 metrics…"):
                    image_b64 = agent.image_to_base64(photo.getvalue())
                    if DEMO:
                        result = demo.analysis()
                    else:
                        result = agent.analyze_skin(image_b64, data["profile"], data["language"], note)
                st.session_state.scan_result = result
                if result["is_face_visible"]:
                    data["scans"] = [{"date": datetime.now().isoformat(timespec="seconds"),
                                      "thumb": thumbnail(image_b64), **result}] + data["scans"][:29]
                    save()
                    st.toast("Skin analysis complete", icon="✨")
            except Exception as exc:  # show a friendly message instead of a crash
                st.error(agent.friendly_error(exc), icon=":material/error:")

        result = st.session_state.get("scan_result")
        if result:
            render_scan_result(result)
        else:
            with st.container(key="card_scan_empty"):
                html(empty("scan", "Your results will appear here",
                           "You'll get a skin score, 8 detailed metrics, visible concerns and a prioritised action plan."))


# ================================================================ AI CONSULTANT
SUGGESTIONS = [
    "Build me a simple routine for oily, acne-prone skin",
    "Can I use vitamin C and niacinamide together?",
    "How do I fade dark spots left by acne?",
    "Which sunscreen suits hot, humid weather?",
    "Is retinol safe for beginners? How do I start?",
    "Why is my skin dry but still breaking out?",
]
AVATAR = ":material/spa:"


def show_markdown(text: str):
    if urdu():
        st.markdown(f'<div class="urdu-text">\n\n{text}\n\n</div>', unsafe_allow_html=True)
    else:
        st.markdown(text)


def page_chat():
    head, button = st.columns([5, 1], vertical_alignment="bottom")
    with head:
        page_head("AI Consultant", "Ask Aura <em>anything</em> about your skin.")
    if button.button("New chat", icon=":material/refresh:", disabled=not data["chat"]):
        data["chat"] = []
        save()
        st.rerun()

    profile, scan = data["profile"], latest_scan()
    known = []
    if profile:
        known.append(f"{cap(profile.get('skin_type')) or 'Unknown'} skin")
        known += profile.get("concerns", [])[:3]
    if scan:
        known.append(f"Last scan {scan['overall_score']}/100")
    html('<div style="margin:-6px 0 14px"><span class="muted" style="font-size:13px;margin-right:8px">Aura knows:</span>'
         + ("".join(chip(esc(k), "accent") for k in known) or chip("Nothing yet. Create your profile for better answers"))
         + "</div>")

    if not data["chat"] and not st.session_state.get("pending_prompt"):
        with st.container(key="card_welcome"):
            html(f'<div class="center"><div class="brand-mark" style="margin:0 auto 12px;width:60px;height:60px;border-radius:20px">'
                 f'{icon("drop", 28)}</div><h2 class="display" style="font-size:30px;padding:0">Hi, I\'m Aura.</h2>'
                 '<p class="muted">Your personal AI skin specialist. Ask about routines, ingredients, breakouts '
                 'or products, or attach a photo with the 📎 button below.</p></div>')
            cols = st.columns(2)
            for i, text in enumerate(SUGGESTIONS):
                cols[i % 2].button(text, key=f"sug_{i}", width="stretch", on_click=go, args=("chat", text))

    for msg in data["chat"]:
        with st.chat_message(msg["role"], avatar=AVATAR if msg["role"] == "assistant" else ":material/person:"):
            if msg.get("thumb"):
                st.image(base64.b64decode(msg["thumb"]), width=220)
            show_markdown(msg["content"])

    entry = st.chat_input("Describe your skin concern, or ask about a product…",
                          accept_file=True, file_type=["jpg", "jpeg", "png", "webp"])
    text, image_b64 = None, None
    if entry:
        text = (entry.text or "").strip()
        if entry.files:
            try:
                image_b64 = agent.image_to_base64(entry.files[0].getvalue())
            except agent.AuraError as exc:
                st.error(str(exc))
        if image_b64 and not text:
            text = "Please look at this photo of my skin and advise me."
    elif st.session_state.get("pending_prompt"):
        text = st.session_state.pop("pending_prompt")

    if text:
        user_msg = {"role": "user", "content": text, "thumb": thumbnail(image_b64, 360) if image_b64 else None}
        data["chat"].append(user_msg)
        with st.chat_message("user", avatar=":material/person:"):
            if image_b64:
                st.image(base64.b64decode(user_msg["thumb"]), width=220)
            st.markdown(text)
        with st.chat_message("assistant", avatar=AVATAR):
            try:
                history = [{"role": m["role"], "content": m["content"]} for m in data["chat"]]
                stream = demo.chat_stream(data["language"]) if DEMO else agent.chat_stream(
                    history, image_b64, data["profile"], scan, data["language"])
                reply = st.write_stream(stream)
                data["chat"].append({"role": "assistant", "content": reply})
            except Exception as exc:
                data["chat"].pop()  # forget the unanswered question so it can be asked again
                st.error(agent.friendly_error(exc), icon=":material/error:")
        data["chat"] = data["chat"][-60:]
        save()


# ================================================================ ROUTINE LAB
GOALS = ["Clear acne", "Fade dark spots", "Deep hydration", "Anti-ageing", "Calm redness",
         "Control oil", "Glow & radiance", "Minimise pores"]
SIZES = {"Minimal · 3 steps": "minimal", "Balanced · 4-5 steps": "balanced", "Complete · 6-7 steps": "complete"}
BUDGETS = ["Budget-friendly", "Mid-range", "Premium"]


def steps_html(steps: list) -> str:
    if not steps:
        return '<p class="muted">No steps.</p>'
    out = ""
    for i, s in enumerate(steps, 1):
        tags = "".join(chip(esc(k), "accent") for k in s["key_ingredients"])
        pick = f'<div class="pick">{icon("star", 14)}{ai(s["budget_pick"])}</div>' if s["budget_pick"] else ""
        out += (f'<div class="t-step"><span class="t-num">{i}</span><div class="t-card">'
                f'<b style="font-size:15px">{ai(s["step"])}</b> {chip(ai(s["frequency"]))}'
                f'<div class="ptype">{ai(s["product_type"])}</div>'
                f'<p><b>How:</b> {ai(s["how_to"])}</p><p><b>Why:</b> {ai(s["why"])}</p>'
                f'<div style="margin-top:10px">{tags}</div>{pick}</div></div>')
    return out


def render_routine(r: dict):
    with st.container(key="dark_routine"):
        html(f'<div class="eyebrow">Your personalised routine</div>'
             f'<h2 class="display" style="font-size:32px;margin:6px 0 0;padding:0">{esc(r["title"])}</h2>'
             f'<p style="color:#d6c6b8;margin:10px 0 14px">{ai(r["summary"])}</p>'
             f'{chip(icon("sun", 14) + f" {len(r["morning"])} AM steps", "glass")}'
             f'{chip(icon("moon", 14) + f" {len(r["evening"])} PM steps", "glass")}'
             f'<p style="color:#e7d9cc;font-size:13.5px;margin:10px 0 0">{icon("calendar", 15)} {ai(r["expected_timeline"])}</p>')

    with st.container(key="card_steps"):
        morning, evening, weekly = st.tabs([":material/wb_sunny: Morning", ":material/bedtime: Evening",
                                            ":material/calendar_month: Weekly"])
        with morning:
            html(steps_html(r["morning"]))
        with evening:
            html(steps_html(r["evening"]))
        with weekly:
            html(steps_html(r["weekly"]))

    c1, c2 = st.columns(2, gap="medium")
    with c1.container(key="card_phases"):
        html('<div class="card-h">How to start</div>' + "".join(
            f'<div class="phase"><b>{ai(p["week"])}</b><span>{ai(p["focus"])}</span></div>' for p in r["introduction_plan"]))
    with c2.container(key="card_tips"):
        html('<div class="card-h">Lifestyle tips</div>' + "".join(pill_row("bulb", t) for t in r["lifestyle_tips"]))
    if r["warnings"]:
        html(f'<div class="alert warn">{icon("shield", 20)}<div><b>Safety notes</b><ul>'
             + "".join(f"<li>{ai(w)}</li>" for w in r["warnings"]) + "</ul></div></div>")


def page_routine():
    page_head("Routine Lab", "A routine designed <em>only</em> for you.",
              "Aura combines your profile, latest scan and goals into a step-by-step AM / PM plan "
              "with a safe way to introduce new actives.")
    left, right = st.columns([1, 1.6], gap="large")
    with left.container(key="card_routine_form"):
        goal = st.pills("Main goal", GOALS, key="r_goal")
        size = st.segmented_control("Routine size", list(SIZES), default="Balanced · 4-5 steps", key="r_size")
        default_budget = (data["profile"] or {}).get("budget") or "Mid-range"
        budget = st.segmented_control("Budget", BUDGETS, default=default_budget, key="r_budget")
        notes = st.text_area("Anything else?", placeholder="e.g. I already own a vitamin C serum; I hate sticky textures",
                             height=90)
        if not data["profile"]:
            st.info("Complete your **Skin Profile** for a much more accurate routine.", icon=":material/lightbulb:")
        generate = st.button("Regenerate routine" if data["routine"] else "Generate my routine", type="primary",
                             icon=":material/auto_awesome:", width="stretch")

    with right:
        if generate:
            prefs = {"goal": goal, "size": SIZES.get(size or "", "balanced"), "budget": budget, "notes": notes}
            try:
                with st.spinner("Formulating your routine…"):
                    data["routine"] = demo.routine() if DEMO else agent.build_routine(
                        prefs, data["profile"], latest_scan(), data["language"])
                save()
                st.toast("Your routine is ready. Track it daily from Overview.", icon="✨")
            except Exception as exc:
                st.error(agent.friendly_error(exc), icon=":material/error:")
        if data["routine"]:
            render_routine(data["routine"])
        else:
            with st.container(key="card_routine_empty"):
                html(empty("routine", "Your routine will appear here",
                           "Pick a goal and routine size, then let Aura build your morning, evening and weekly plan."))


# ================================================================ INGREDIENT LAB
SAMPLE_INCI = ("Aqua, Glycerin, Niacinamide, Butylene Glycol, Sodium Hyaluronate, Panthenol, Centella Asiatica Extract, "
               "Ceramide NP, Allantoin, Carbomer, Phenoxyethanol, Ethylhexylglycerin, Parfum")
RATING = {"beneficial": "good", "neutral": "", "caution": "warn", "avoid": "bad"}
VERDICT = {"great match": "good", "good match": "good", "use with caution": "warn", "not recommended": "bad"}


def fill_sample():
    st.session_state.inci = SAMPLE_INCI


def render_ingredients(r: dict):
    with st.container(key="card_verdict"):
        c1, c2 = st.columns([1, 2.4], vertical_alignment="center")
        with c1:
            html(ring(r["suitability_score"], "Match", 140))
        with c2:
            flags = "".join(chip(ai(f["label"]), {"danger": "bad", "warning": "warn"}.get(f["level"], "info")) for f in r["flags"])
            html(f'<div class="eyebrow">{ai(r["product_guess"])}</div>'
                 f'<div class="display" style="font-size:30px;color:var(--{VERDICT[r["verdict"]]})">{cap(r["verdict"])}</div>'
                 f'<p style="color:var(--ink-2);margin:4px 0 10px">{ai(r["verdict_summary"])}</p>{flags}')

    c1, c2 = st.columns(2, gap="medium")
    with c1.container(key="card_highlights"):
        html('<div class="card-h">Highlights</div>' + "".join(pill_row("check", h, kind="good") for h in r["highlights"]))
    with c2.container(key="card_howto"):
        conflicts = ""
        if r["conflicts"]:
            conflicts = (f'<div class="alert warn" style="margin-top:14px">{icon("alert", 20)}<div><b>Conflicts with your routine</b>'
                         f'<ul>{"".join(f"<li>{ai(c)}</li>" for c in r["conflicts"])}</ul></div></div>')
        html(f'<div class="card-h">How to use</div><p style="margin:0">{ai(r["how_to_use"])}</p>{conflicts}')

    with st.container(key="card_table"):
        rows = "".join(
            f'<tr><td>{esc(x["name"])}</td><td class="muted">{ai(x["function"])}</td>'
            f'<td>{chip(x["rating"], RATING[x["rating"]])}</td>'
            f'<td><span class="como" title="{x["comedogenic"]}/5">'
            + "".join(f'<i class="{"on" if n <= x["comedogenic"] else ""}"></i>' for n in range(1, 6))
            + f'</span></td><td style="font-size:13px">{ai(x["note"])}</td></tr>'
            for x in r["ingredients"])
        html(f'<div class="card-h">Ingredient breakdown <span class="muted" style="font-size:13px;font-weight:500">'
             f'{len(r["ingredients"])} ingredients</span></div><div style="overflow-x:auto"><table class="ing-table">'
             f'<thead><tr><th>Ingredient</th><th>Function</th><th>For you</th><th>Pore-clog</th><th>Note</th></tr></thead>'
             f'<tbody>{rows}</tbody></table></div>')


def page_ingredients():
    page_head("Ingredient Lab", "Is this product <em>right</em> for your skin?",
              "Paste an ingredient list or upload a photo of the back label. Aura rates every ingredient for your skin "
              "and flags irritants, pore-cloggers and conflicts.")
    left, right = st.columns([1, 1.6], gap="large")
    with left.container(key="card_inci"):
        text = st.text_area("Ingredient list (INCI)", key="inci", height=170, placeholder="Aqua, Glycerin, Niacinamide…")
        st.button("Try a sample", on_click=fill_sample, type="tertiary", icon=":material/science:")
        label = st.file_uploader("…or a photo of the label", type=["jpg", "jpeg", "png", "webp"])
        check = st.button("Check ingredients", type="primary", icon=":material/fact_check:", width="stretch")

    with right:
        if check:
            if not text.strip() and not label:
                st.warning("Paste an ingredient list or add a label photo first.")
            else:
                try:
                    with st.spinner("Reading the formula…"):
                        if DEMO:
                            report = demo.ingredients()
                        else:
                            image_b64 = agent.image_to_base64(label.getvalue()) if label else None
                            report = agent.check_ingredients(text, image_b64, data["profile"], data["language"])
                    data["ingredient_report"] = report
                    save()
                except Exception as exc:
                    st.error(agent.friendly_error(exc), icon=":material/error:")
        if data["ingredient_report"]:
            render_ingredients(data["ingredient_report"])
        else:
            with st.container(key="card_ing_empty"):
                html(empty("flask", "Your report will appear here",
                           "Every ingredient rated for your skin type, with a clear verdict and how to use it."))


# ================================================================ PROFILE
OPTIONS = {
    "age": ["Under 18", "18-24", "25-34", "35-44", "45-54", "55+"],
    "gender": ["Female", "Male", "Prefer not to say"],
    "skin_type": ["Oily", "Dry", "Combination", "Normal", "Sensitive", "Not sure"],
    "concerns": ["Acne", "Blackheads", "Dark spots", "Uneven tone", "Dullness", "Dryness", "Oiliness",
                 "Large pores", "Redness", "Fine lines", "Dark circles", "Sun damage"],
    "sensitivity": ["Low", "Moderate", "High"],
    "climate": ["Hot & humid", "Hot & dry", "Temperate", "Cold & dry", "Varies by season"],
    "pregnant": ["No", "Pregnant", "Breastfeeding", "Trying to conceive"],
    "budget": BUDGETS,
}


def page_profile():
    page_head("Skin Profile", "Help Aura <em>know</em> your skin.",
              "Your data is saved only on this computer. The more Aura knows, the more precise every scan, "
              "routine and answer becomes.")
    p = data["profile"] or {}

    def pick(label, key, help_text=None):
        value = p.get(key)
        return st.pills(label, OPTIONS[key], default=value if value in OPTIONS[key] else None, key=f"p_{key}", help=help_text)

    with st.form("profile_form", border=False), st.container(key="card_profile_form"):
        name = st.text_input("Your name", value=p.get("name", ""), placeholder="e.g. Ayesha")
        c1, c2 = st.columns(2, gap="large")
        with c1:
            age = pick("Age range", "age")
        with c2:
            gender = pick("Gender", "gender")
        skin_type = pick("Skin type", "skin_type",
                         "Shiny all over = oily · tight & flaky = dry · oily T-zone only = combination")
        c1, c2 = st.columns(2, gap="large")
        with c1:
            sensitivity = pick("Sensitivity", "sensitivity", "How easily does your skin sting, itch or turn red?")
        with c2:
            budget = pick("Budget", "budget")
        climate = pick("Climate", "climate")
        pregnant = pick("Pregnancy / breastfeeding", "pregnant", "Some actives aren't safe during pregnancy")
        concerns = st.pills("Main concerns (choose all that apply)", OPTIONS["concerns"], selection_mode="multi",
                            default=[c for c in p.get("concerns", []) if c in OPTIONS["concerns"]], key="p_concerns")
        c1, c2 = st.columns(2, gap="large")
        allergies = c1.text_input("Allergies or ingredients to avoid", value=p.get("allergies", ""), placeholder="e.g. fragrance, nuts")
        goals = c2.text_input("Your skin goals", value=p.get("goals", ""), placeholder="e.g. clear skin before my wedding")
        products = st.text_area("Products you use now", value=p.get("current_products", ""), height=80,
                                placeholder="e.g. foaming cleanser, niacinamide serum, SPF 50")
        if st.form_submit_button("Save profile", type="primary", icon=":material/check:"):
            data["profile"] = {
                "name": name.strip(), "age": age, "gender": gender, "skin_type": skin_type, "concerns": concerns,
                "sensitivity": sensitivity, "climate": climate, "pregnant": pregnant, "budget": budget,
                "allergies": allergies.strip(), "goals": goals.strip(), "current_products": products.strip(),
            }
            save()
            st.toast("Profile saved. Aura now knows your skin.", icon="✅")

    with st.expander("Danger zone"):
        sure = st.checkbox("Yes, delete my profile, scans, routine and chat")
        if st.button("Delete all my data", icon=":material/delete:", disabled=not sure):
            st.session_state.data = storage.reset()
            st.session_state.pop("scan_result", None)
            st.rerun()


# ---------------------------------------------------------------- router
{
    "home": page_home, "scan": page_scan, "chat": page_chat,
    "routine": page_routine, "ingredients": page_ingredients, "profile": page_profile,
}[st.session_state.page]()
