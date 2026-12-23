<div align="center">

# 💧 Aura Skin Lab

### Your skin, understood by AI.

An AI skincare agent that **scans your skin**, **builds your routine** and **checks any product**,
in English, Roman Urdu or اردو.

<br/>

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.68-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Claude](https://img.shields.io/badge/Claude-Opus%205.5-B8664D?style=for-the-badge&logo=anthropic&logoColor=white)
![Pydantic](https://img.shields.io/badge/Pydantic-2-E92063?style=for-the-badge&logo=pydantic&logoColor=white)

**AI Lab Project**

<br/>

<img src="docs/screenshots/home.png" alt="Aura Skin Lab overview screen" width="92%"/>

</div>

<br/>

## ✨ What it does

Aura works like a personal skin specialist. You fill in your skin profile once, then:

| | Feature | What you get |
|:-:|---|---|
| 📸 | **Skin Scan** | Upload a selfie or use the camera. The AI gives a skin score, rates 8 metrics (hydration, oil balance, texture, pores, calmness, even tone, clarity, firmness), lists concerns and strengths, and tells you when to see a dermatologist. |
| 💬 | **AI Consultant** | A chat that streams its replies live, remembers your profile and latest scan, and accepts product photos. |
| 🗓️ | **Routine Lab** | A personal morning, evening and weekly routine, with a safe week-by-week plan for starting actives. |
| 🧪 | **Ingredient Lab** | Paste an ingredient list or upload a label photo. Every ingredient is rated for *your* skin. |
| 🏠 | **Overview** | Score ring, progress chart, a daily routine checklist and a streak counter. |
| 🌐 | **Three languages** | The AI answers in English, Roman Urdu or Urdu script, whichever you pick in the sidebar. |

<br/>

## 🖼️ Screenshots

<table>
  <tr>
    <td width="50%"><img src="docs/screenshots/scan.png" alt="Skin Scan"/><p align="center"><b>Skin Scan</b>: score ring and 8 skin metrics</p></td>
    <td width="50%"><img src="docs/screenshots/chat.png" alt="AI Consultant"/><p align="center"><b>AI Consultant</b>: a chat that knows your skin</p></td>
  </tr>
  <tr>
    <td width="50%"><img src="docs/screenshots/routine.png" alt="Routine Lab"/><p align="center"><b>Routine Lab</b>: AM / PM routine and checklist</p></td>
    <td width="50%"><img src="docs/screenshots/ingredients.png" alt="Ingredient Lab"/><p align="center"><b>Ingredient Lab</b>: every ingredient rated</p></td>
  </tr>
  <tr>
    <td colspan="2" align="center"><img src="docs/screenshots/profile.png" alt="Skin Profile" width="50%"/><p align="center"><b>Skin Profile</b>: filled in once, used everywhere</p></td>
  </tr>
</table>

<br/>

## 🧰 Tech stack

| Tool | Role in the project |
|---|---|
| **Python 3.13** | The only language used. No JavaScript. |
| **Streamlit** | Builds the whole web interface (pages, chat, camera, uploads) from Python. |
| **Anthropic Python SDK** | Official library for talking to Claude. |
| **Claude Opus 5.5** (`claude-opus-5-5`) | Reads photos, reasons about skin and writes the answers. |
| **Pydantic** | Defines the exact JSON shape of every AI answer. |
| **Pillow** | Resizes and compresses photos before they are sent. |
| **python-dotenv** | Loads the API key from `.env`. |
| **Custom CSS** | The premium look: Manrope font, warm palette, cards and the score ring. |

<br/>

## 🧠 How it works

```mermaid
flowchart LR
    U([👤 User]) --> A[app.py<br/>Streamlit UI]
    A --> G[agent.py<br/>prompts + photos]
    G --> C[(Claude API<br/>claude-opus-5-5)]
    C --> G
    G -. no API key .-> D[demo.py<br/>sample answers]
    G --- S[schemas.py<br/>Pydantic models]
    A --> T[storage.py<br/>data/aura_data.json]
    A --- V[ui.py<br/>design system]
```

1. **Structured output.** `client.beta.messages.parse(..., output_format=SkinAnalysis)` makes Claude return JSON that
   matches a Pydantic model, so the app can draw scores, bars and cards from it without guessing.
2. **Vision.** The photo is resized with Pillow (max 1280 px, JPEG) and sent as a base64 image block.
3. **Streaming chat.** `client.beta.messages.stream(...)` sends text as it is written, and `st.write_stream` shows it live.
4. **Personalisation.** Your profile, latest scan and chosen language go into every request.
5. **Language rule.** The selected language is added as a final system message, so even a long English chat switches to Roman Urdu when you ask.
6. **Safety.** The persona never diagnoses and refers worrying signs to a dermatologist. Refusals and errors become friendly messages, and a server-side fallback answers if the main model declines.

<details>
<summary><b>Example: describing the answer with Pydantic</b></summary>

```python
class SkinAnalysis(BaseModel):
    overall_score: int
    skin_type: Literal["oily", "dry", "combination", "normal", "sensitive"]
    metrics: Metrics              # 8 scores from 0 to 100
    concerns: List[Concern]
    recommendations: List[Recommendation]
    see_dermatologist: bool

msg = client.beta.messages.parse(
    model="claude-opus-5-5",
    output_format=SkinAnalysis,
    thinking={"type": "adaptive"},
    messages=[{"role": "user", "content": [photo, prompt]}],
)
result = msg.parsed_output        # a ready-to-use SkinAnalysis object
```

</details>

<br/>

## 🚀 Run it locally

```bash
# 1. clone and enter the project
git clone https://github.com/saadirfan15/aura-skin-lab.git
cd aura-skin-lab

# 2. create a virtual environment
python -m venv .venv
.venv\Scripts\activate          # Mac / Linux: source .venv/bin/activate

# 3. install the packages
pip install -r requirements.txt

# 4. add your Claude API key
copy .env.example .env          # Mac / Linux: cp .env.example .env
# then paste your key after ANTHROPIC_API_KEY=

# 5. start the app
streamlit run app.py            # opens http://localhost:8501
```

> [!TIP]
> **No API key yet?** The app starts in **demo mode** with realistic sample answers on every page,
> so the full interface can still be shown. Get a key from the [Claude Console](https://platform.claude.com).

<br/>

## 📁 Project structure

```
aura-skin-lab/
├── app.py                  # Streamlit app: sidebar and the 6 pages
├── requirements.txt        # Python packages
├── .env.example            # template for your API key
├── .streamlit/
│   └── config.toml         # theme colours and font
├── skincare/
│   ├── agent.py            # the AI agent: persona, prompts, Claude calls
│   ├── schemas.py          # Pydantic models for every AI answer
│   ├── ui.py               # CSS design system, score ring, cards
│   ├── storage.py          # saves data to data/aura_data.json
│   ├── demo.py             # sample answers for demo mode
│   └── demo_data.json
└── docs/screenshots/       # images used in this README
```

<br/>

## 🔒 Privacy

- Your profile, scans and routine are saved **only on your computer** in `data/aura_data.json` (ignored by git).
- Photos go to the AI for analysis and are not stored on any server by the app.
- The API key lives in `.env`, which is never committed.

<br/>

## 👥 Group members

<div align="center">

| Name | Roll number |
|---|---|
| **Saad Irfan** | SU92-BCSFM-S26-001 |
| **Haseeb Ahmad** | SU92-BCSFM-S26-009 |
| **Awais Hassan** | SU92-BCSFM-S26-020 |
| **Abdul Hadi** | SU92-BCSFM-S26-014 |
| **Inayat Ghous** | SU92-BCSFM-S26-010 |

</div>

<br/>

## ⚠️ Disclaimer

Aura gives educational skincare guidance. It is **not** a medical diagnosis. For anything worrying, please see a dermatologist.

<div align="center">
<br/>
<sub>Made with 💧 for the AI Lab</sub>
</div>
