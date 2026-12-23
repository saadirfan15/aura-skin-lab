"""Sample answers used in demo mode (when no API key is set)."""

import json
import time
from pathlib import Path

_DATA = json.loads((Path(__file__).parent / "demo_data.json").read_text(encoding="utf-8"))

# The sample chat reply in each language the app offers.
CHAT_REPLIES = {
    "English": _DATA["chat_reply"],
    "Roman Urdu": """Shukriya sawal poochne ka! Main abhi **demo mode** mein hoon, is liye ye ek sample jawab hai.

Ek simple aur dermatologist-approved routine ye hai:

- **Subah:** gentle cleanser → niacinamide serum → halka moisturizer → **SPF 50**
- **Raat:** cleanser → treatment (hafte mein 2 baar BHA, ya azelaic acid) → barrier cream

Kuch zaroori usool:
1. **Har roz sunscreen lagayein.** Daagh aur budhapay se bachne ka sab se behtareen tareeqa yahi hai.
2. **Ek waqt mein sirf ek naya active** shuru karein, aur do hafte ka faasla rakhein.
3. Naya product pehle jaw line par 48 ghante **patch test** karein.

Asli, aap ki skin ke mutabiq AI mashwaray ke liye `.env` file mein apni Claude API key daalein. 🌿""",
    "اردو": """سوال پوچھنے کا شکریہ! میں ابھی **ڈیمو موڈ** میں ہوں، اس لیے یہ ایک نمونہ جواب ہے۔

ایک آسان روٹین جو ماہرِ جلد بھی تجویز کرتے ہیں:

- **صبح:** نرم cleanser ← niacinamide serum ← ہلکا moisturizer ← **SPF 50**
- **رات:** cleanser ← علاج (ہفتے میں دو بار BHA، یا azelaic acid) ← barrier cream

چند ضروری اصول:
1. **روزانہ sunscreen لگائیں۔** داغ اور بڑھاپے سے بچنے کا یہی سب سے بہترین طریقہ ہے۔
2. **ایک وقت میں صرف ایک نیا active** شروع کریں، اور دو ہفتے کا وقفہ رکھیں۔
3. نیا پروڈکٹ پہلے جبڑے کی لکیر پر 48 گھنٹے **patch test** کریں۔

اپنی جلد کے مطابق اصل AI مشورے کے لیے `.env` فائل میں اپنی Claude API key ڈالیں۔ 🌿""",
}


def analysis() -> dict:
    time.sleep(2)  # pretend the AI is thinking
    return _DATA["analysis"]


def routine() -> dict:
    time.sleep(1.5)
    return _DATA["routine"]


def ingredients() -> dict:
    time.sleep(1.5)
    return _DATA["ingredients"]


def chat_stream(language: str = "English"):
    reply = CHAT_REPLIES.get(language, CHAT_REPLIES["English"])
    for word in reply.split(" "):
        time.sleep(0.02)
        yield word + " "
