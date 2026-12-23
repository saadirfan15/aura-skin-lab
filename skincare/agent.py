"""Aura — the AI skin specialist. All calls to Claude live in this file."""

import base64
import io
import os

import anthropic
from PIL import Image

from .schemas import IngredientReport, Routine, SkinAnalysis

MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")

# If a safety classifier declines a request, the API re-runs it on
# Anthropic's recommended fallback model instead of failing.
FALLBACK = {
    "betas": ["server-side-fallback-2026-07-01"],
    "fallbacks": "default",
}


class AuraError(Exception):
    """An error with a message that is safe to show to the user."""


_client = None


def client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        _client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment
    return _client


def has_credentials() -> bool:
    return any(os.getenv(k) for k in ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_PROFILE"))


# ---------------------------------------------------------------- prompts

_SAME_LANGUAGE = (" Use this language for every reply, even if the user writes in English or earlier messages "
                  "in the conversation were in another language.")

LANGUAGE_RULES = {
    "English": "LANGUAGE: Write every user-facing string in clear, friendly English." + _SAME_LANGUAGE,
    "Roman Urdu": "LANGUAGE: Write every user-facing string in Roman Urdu: Urdu words written in English letters, "
                  "the way people text in Pakistan (e.g. \"Aap ki skin thori oily hai, is liye halka moisturizer "
                  "use karein.\"). Do NOT use Urdu script and do NOT answer in English. Keep ingredient and product "
                  "names in English." + _SAME_LANGUAGE,
    "اردو": "LANGUAGE: Write every user-facing string in Urdu script (اردو), not in English and not in Roman Urdu. "
            "Keep ingredient and product names in English." + _SAME_LANGUAGE,
}

PERSONA = """You are Aura, the AI skin specialist inside "Aura Skin Lab", a premium skincare app.
You combine the knowledge of a board-certified dermatologist, a cosmetic chemist and a kind, honest esthetician.

How you work:
- Base advice on dermatology evidence (retinoids, niacinamide, azelaic acid, sunscreen, ceramides...). Avoid hype and myths, and say so when evidence is weak.
- Personalise everything to the user's profile: skin type, concerns, sensitivity, age, climate, budget, pregnancy status, allergies and current products.
- Recommend generic product types and key ingredients first; brand examples are optional and must be widely available. Never invent products.
- Safety first: pregnancy/breastfeeding means no retinoids, high-dose salicylic acid or hydroquinone. Mention daily SPF when relevant. Suggest patch testing for new actives. Warn about conflicts (e.g. retinoid + strong AHA/BHA the same night).
- You are not a doctor and cannot diagnose. For changing moles, bleeding or non-healing spots, severe or cystic acne, sudden rashes, infections or anything worrying, calmly recommend an in-person dermatologist."""


def profile_text(profile: dict | None) -> str:
    if not profile:
        return "No profile yet. Ask briefly for skin type and main concerns if it matters."
    labels = {
        "name": "Name", "age": "Age range", "gender": "Gender", "skin_type": "Self-reported skin type",
        "concerns": "Main concerns", "sensitivity": "Sensitivity", "climate": "Climate",
        "pregnant": "Pregnancy/breastfeeding", "allergies": "Allergies/avoid",
        "current_products": "Current products", "budget": "Budget", "goals": "Goals",
    }
    lines = []
    for key, label in labels.items():
        value = profile.get(key)
        if isinstance(value, list):
            value = ", ".join(value)
        if value:
            lines.append(f"{label}: {value}")
    return "\n".join(lines) or "Profile is mostly empty."


def scan_text(scan: dict | None) -> str:
    if not scan:
        return ""
    metrics = ", ".join(f"{k} {v}" for k, v in scan["metrics"].items())
    concerns = ", ".join(f"{c['name']} ({c['severity']})" for c in scan["concerns"]) or "none"
    return (f"\nLatest skin scan ({scan.get('date', 'recent')[:10]}): overall {scan['overall_score']}/100, "
            f"type {scan['skin_type']}. Metrics (higher is better): {metrics}. Concerns: {concerns}.")


def system_prompt(task: str, profile=None, scan=None, language="English") -> list:
    rules = LANGUAGE_RULES.get(language, LANGUAGE_RULES["English"])
    context = f"{task}\n\n<user_profile>\n{profile_text(profile)}{scan_text(scan)}\n</user_profile>\n\n{rules}"
    return [{"type": "text", "text": PERSONA}, {"type": "text", "text": context}]


# ---------------------------------------------------------------- images

def image_to_base64(image_bytes: bytes, max_side: int = 1280) -> str:
    """Shrink a photo and return it as base64 JPEG (smaller = faster + cheaper)."""
    try:
        img = Image.open(io.BytesIO(image_bytes))
    except Exception as exc:
        raise AuraError("This image format isn't supported. Try a JPG or PNG.") from exc
    img = img.convert("RGB")
    img.thumbnail((max_side, max_side))
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=88)
    return base64.b64encode(buffer.getvalue()).decode()


def image_block(b64_jpeg: str) -> dict:
    return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": b64_jpeg}}


# ---------------------------------------------------------------- helpers

def friendly_error(exc: Exception) -> str:
    if isinstance(exc, AuraError):
        return str(exc)
    if isinstance(exc, anthropic.AuthenticationError):
        return "Your Claude API key is invalid. Check ANTHROPIC_API_KEY in the .env file."
    if isinstance(exc, anthropic.RateLimitError):
        return "Too many requests right now. Please wait a moment and try again."
    if isinstance(exc, anthropic.BadRequestError):
        return "The request could not be processed (the image may be too large or unsupported)."
    if isinstance(exc, anthropic.APIConnectionError):
        return "Could not connect to the AI service. Check your internet connection."
    if isinstance(exc, anthropic.APIStatusError):
        return "The AI service is temporarily unavailable. Please try again."
    return f"Something went wrong: {exc}"


def check_stop(message) -> None:
    if message.stop_reason == "refusal":
        raise AuraError("The AI declined this request. Please rephrase it or try a different photo.")
    if message.stop_reason == "max_tokens":
        raise AuraError("The AI response was cut short. Please try again.")


def structured(system, content, output_format, effort="medium"):
    """Ask Claude for JSON that matches a Pydantic model and return it as a dict."""
    message = client().beta.messages.parse(
        model=MODEL,
        max_tokens=16000,
        thinking={"type": "adaptive"},
        output_config={"effort": effort},
        output_format=output_format,
        system=system,
        messages=[{"role": "user", "content": content}],
        **FALLBACK,
    )
    check_stop(message)
    if message.parsed_output is None:
        raise AuraError("The AI returned an unexpected format. Please try again.")
    return message.parsed_output.model_dump()


# ---------------------------------------------------------------- tasks

def analyze_skin(image_b64: str, profile=None, language="English", note="") -> dict:
    system = system_prompt(
        """TASK: Analyse the attached face photo like a careful dermatologist during a visual consultation.
- Judge only what is visible; lighting, filters and makeup distort results, so lower confidence and say so in image_quality_note.
- Metrics are 0-100 where higher is ALWAYS healthier. Be realistic: most real skin scores 55-85; reserve 90+ for excellent skin.
- If no face/skin is visible, set is_face_visible=false, overall_score=0 and explain in headline.
- Never comment on attractiveness, identity or ethnicity; only skin health. Be encouraging and kind.""",
        profile=profile, language=language,
    )
    content = [image_block(image_b64), {"type": "text", "text": f"User note: {note}" if note else "Please analyse my skin."}]
    return structured(system, content, SkinAnalysis, effort="high")


def build_routine(preferences: dict, profile=None, scan=None, language="English") -> dict:
    system = system_prompt(
        """TASK: Design a complete, personalised skincare routine.
- Respect the size preference: minimal = 3 AM / 3 PM steps max; balanced = 4-5; complete = up to 7.
- Order steps correctly (thinnest to thickest; SPF last in the morning). Never stack conflicting actives on the same night; alternate them.
- Fit the budget and keep it realistic for daily life.""",
        profile=profile, scan=scan, language=language,
    )
    text = (f"Preferences:\n- Size: {preferences.get('size', 'balanced')}\n"
            f"- Main goal: {preferences.get('goal') or 'healthy, clear skin'}\n"
            f"- Budget: {preferences.get('budget') or 'moderate'}\n"
            f"- Extra notes: {preferences.get('notes') or 'none'}")
    return structured(system, [{"type": "text", "text": text}], Routine)


def check_ingredients(text: str = "", image_b64: str | None = None, profile=None, language="English") -> dict:
    system = system_prompt(
        """TASK: Analyse a cosmetic product's ingredient list (INCI) for this specific user.
- If an image is given, read the ingredient list from the label first. If unreadable, return what you can and explain in verdict_summary.
- Rate every ingredient for THIS user's skin type, concerns, sensitivity, allergies and pregnancy status.
- Point out conflicts with the user's current products.""",
        profile=profile, language=language,
    )
    content = []
    if image_b64:
        content.append(image_block(image_b64))
    content.append({"type": "text", "text": f"Ingredient list:\n{text}" if text.strip()
                    else "Read the ingredient list from this label and analyse it."})
    return structured(system, content, IngredientReport)


def chat_stream(history: list, image_b64: str | None = None, profile=None, scan=None, language="English"):
    """Yield the consultant's reply piece by piece (for st.write_stream).

    history: [{"role": "user"|"assistant", "content": str}, ...] ending with a user turn.
    """
    system = system_prompt(
        """TASK: You are in a live chat consultation.
- Be warm, concise and practical. Use short paragraphs, **bold** for key terms, and bullet lists for steps.
- Ask at most one clarifying question when truly needed.
- If the user shares a photo, describe what you observe about the skin before advising.""",
        profile=profile, scan=scan, language=language,
    )
    messages = [{"role": m["role"], "content": m["content"]} for m in history[-30:] if m["content"].strip()]
    while messages and messages[0]["role"] != "user":
        messages.pop(0)
    if image_b64:
        last = messages[-1]
        last["content"] = [image_block(image_b64), {"type": "text", "text": last["content"]}]
    # Repeat the language rule right after the newest message so the reply follows
    # the selected language even when the chat so far was in another one.
    messages.append({"role": "system", "content": LANGUAGE_RULES.get(language, LANGUAGE_RULES["English"])})

    with client().beta.messages.stream(
        model=MODEL,
        max_tokens=64000,
        thinking={"type": "adaptive"},
        output_config={"effort": "medium"},
        system=system,
        messages=messages,
        **FALLBACK,
    ) as stream:
        for text in stream.text_stream:
            yield text
        final = stream.get_final_message()
    if final.stop_reason == "refusal":
        yield "\n\n*I can't help with that one. Try asking about your skin in a different way.*"
