# Guide 3: How We Built This Project

This guide describes the design, data source, and implementation of the Indian Government Schemes application.

---

## Data Source

The **dataset** used in this project is based on the **Indian Government Schemes** data and notebook from Kaggle:

- **Reference:** [IIT Delhi – Indian Government Schemes (Kaggle Notebook)](https://www.kaggle.com/code/arbazdevhive/iitdelhi/notebook)  
- **Credit:** IIT Delhi / Kaggle (arbazdevhive).

The dataset consists of **state-wise and central government scheme documents** in text form. In this repo they are organized under `dataset/` as:

- One folder per **state/UT** (e.g. `gujarat/`, `bihar/`, `central/`).
- Multiple **`.txt` files** per folder, each containing the description of one scheme (eligibility, benefits, application process, links, etc.).

We use this structure to **train a recommendation pipeline** that suggests schemes based on user profile (state, gender, category, area urban/rural, include central schemes).

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER (Browser)                            │
└───────────────────────────────┬─────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│  Flask App (app.py)                                              │
│  • /              → Find schemes (form)                         │
│  • /new-schemes   → List of Government Schemes (Wikipedia)       │
│  • /about         → About (UPES Major Project)                   │
│  • /how-it-works  → How it Works                                 │
│  • /api/predict   → Predict schemes (model + GPT rectification)   │
│  • /api/scheme-details → Enriched details + search query (GPT)   │
│  • /api/new-schemes   → Wikipedia scheme list                    │
└───────┬─────────────────────────────┬───────────────────────────┘
        │                             │
        ▼                             ▼
┌───────────────────┐       ┌───────────────────┐
│ model_output/     │       │ test_local/.env    │
│ • scheme_model.pkl│       │ OPENAI_API_KEY     │
│ • schemes_metadata│       │ (ChatGPT)          │
└────────┬──────────┘       └───────────────────┘
         │
         ▼
┌───────────────────┐
│ dataset/          │
│ (state-wise .txt)  │
│ Source: Kaggle    │
│ (IIT Delhi ref)   │
└───────────────────┘
```

---

## How We Built It

### 1. Dataset and Training (Separate from the App)

- **Source:** Kaggle notebook [IIT Delhi – Indian Government Schemes](https://www.kaggle.com/code/arbazdevhive/iitdelhi/notebook); data arranged as state-wise `.txt` files in `dataset/`.
- **Loading:** `model_training/load_dataset.py` scans `dataset/`, reads each `.txt`, infers scheme name from the first meaningful lines, and builds a list of `{id, state, state_slug, name, text, filepath}`.
- **Eligibility extraction:** `model_training/build_metadata.py` uses **keyword rules** on the scheme text to infer:
  - **Categories** (e.g. farmer, women, student, BPL, SC/ST, senior citizen, unorganized worker).
  - **Area** (rural / urban / both).
  - **Gender** (male / female / any).
  - **Age** (min/max when mentioned).
  - **Income** (e.g. “Rs. X lakh”).
  - **Scheme/official URL** when present (e.g. gov.in / nic.in).
- **Training:** `model_training/train_model.py`:
  - Builds **TF-IDF** on scheme name + text (TF-IDF recomputed at predict time; model stored via joblib).
  - For a given user profile, **filters** schemes by state, category, area, gender, and optionally central schemes.
  - **Ranks** remaining schemes by similarity to the user profile.
  - Saves `scheme_model.pkl` and `schemes_metadata.json`; optionally runs a simple coverage-style evaluation.
- **Metadata-only path:** `model_training/build_metadata_only.py` generates only `schemes_metadata.json` (no sklearn), so the app can run even when full training is not possible.

All of this lives under **`model_training/`**; the Flask app **does not** train the model, it only **loads** the saved artifacts.

### 2. Flask Application

- **Framework:** Flask + Flask-CORS.
- **Config:** Paths point to `model_output/`; OpenAI key is read from `test_local/.env`.
- **Prediction flow:**
  - User submits profile (state, gender, category, area urban/rural, include central schemes).
  - App normalizes input and calls the trained model (or metadata fallback) to get applicable schemes.
  - Each scheme's text is **rectified** via ChatGPT (e.g. "check official source for latest updates") before being sent to the front end. Scheme **link** (official URL when available) is included.
- **Scheme details:** On scheme click, the front end calls `/api/scheme-details` with name and text; the backend uses **ChatGPT** to produce a structured summary (what it is, eligibility, benefits, how to apply) and a short **1–2 line Google search query**. The UI shows **Search on Google** and **Official site** (when link is present).
- **New schemes:** `/api/new-schemes` fetches the **list of Indian government schemes** from the [Wikipedia list](https://en.wikipedia.org/wiki/List_of_schemes_of_the_government_of_India) (parsed from the main wikitable; cached for 1 hour).

### 3. Front End

- **Templates:** Jinja2 (`templates/base.html`, `index.html`, `new_schemes.html`, `about.html`, `how_it_works.html`). Base template includes **Government of India** branding: tricolor strips, Ashoka Chakra (SVG) and National Emblem image in the header, "भारत सरकार / Government of India / Welfare Schemes Portal", and footer disclaimer (**UPES Major Project**).
- **Styling:** Custom CSS (`static/css/style.css`) — **white professional theme** with Indian tricolor accents (saffron, white, green), navy text, form layout, **fixed scrollable** details panel, scrollable scheme list with hover effects. Toggle for "Include Central schemes" has black background.
- **Behaviour:** Form submit → `/api/predict` → render scheme cards; click card → `/api/scheme-details` → show summary, **Search on Google** link (GPT query), and **Official site** link when available. Gender = Female auto-sets Category to Women.

### 4. Design Decisions

| Decision | Reason |
|----------|--------|
| **Separate training folder** | Training is heavy and environment-dependent; the app only needs saved model + metadata. |
| **Keyword-based eligibility** | Dataset is unstructured text; keyword rules are transparent and work without labeled data. |
| **TF-IDF + filter** | Combines rule-based filtering with simple text similarity for ranking. |
| **ChatGPT for details** | Enriches raw scheme text into a clear, consistent summary. |
| **ChatGPT rectification** | Adds a light “sanity check” layer before showing scheme text to users. |
| **Metadata-only fallback** | Ensures the app works even when full model training fails (e.g. sklearn/env issues). |
| **Wikipedia for scheme list** | Stable, structured list of schemes (CS/CSS, ministry, year, sector) instead of RSS/news. |
| **Government of India UI** | Tricolor theme, official branding, and UPES Major Project disclaimer for clarity. |

---

## Project Layout (Relevant Parts)

```
Indian_Gov_Schemes/
├── document/                          # Guides (this folder)
│   ├── 01-how-to-train-the-dataset.md
│   ├── 02-how-to-run-the-project.md
│   └── 03-how-we-built-this-project.md
├── model_training/                    # Training only
│   ├── config.py
│   ├── load_dataset.py
│   ├── build_metadata.py
│   ├── train_model.py
│   ├── run_training.py
│   └── build_metadata_only.py
├── model_output/                      # Generated by training
│   ├── scheme_model.pkl
│   └── schemes_metadata.json
├── dataset/                           # From Kaggle (IIT Delhi ref)
│   ├── central/
│   ├── gujarat/
│   ├── bihar/
│   └── ...
├── test_local/
│   └── .env                           # OPENAI_API_KEY
├── templates/   # base, index, new_schemes, about, how_it_works
├── static/      # css, js, images (e.g. emblem logo)
├── app.py
├── requirenments.txt
└── README.md
```

---

## Data Source Reference (Again)

- **Kaggle notebook (data source and reference):**  
  **https://www.kaggle.com/code/arbazdevhive/iitdelhi/notebook**

This project uses that dataset to train a scheme-recommendation pipeline and to power the Flask app described in Guides 1 and 2.
