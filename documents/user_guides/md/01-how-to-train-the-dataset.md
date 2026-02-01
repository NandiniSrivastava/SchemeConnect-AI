# Guide 1: How to Train the Dataset

This guide explains how to train the Indian Government Schemes model using the dataset in this project.

---

## Prerequisites

- **Python 3.8+** (3.11 recommended)
- **Dataset** in place under `dataset/` (state-wise folders with `.txt` scheme files)
- **Dependencies** installed:  
  `pip install -r requirenments.txt`

---

## Dataset Structure

The dataset is organized by state/UT:

```
dataset/
├── andhra-pradesh/
│   ├── state_andhra-pradesh_doc_1.txt
│   └── ...
├── bihar/
├── central/
├── gujarat/
├── ...
└── west-bengal/
```

Each `.txt` file contains scheme description text (eligibility, benefits, how to apply, etc.).  
**Data source reference:** [IIT Delhi – Indian Government Schemes (Kaggle)](https://www.kaggle.com/code/arbazdevhive/iitdelhi/notebook)

---

## Training Options

### Option A: Metadata only (no ML model)

Use this if you only need filtering by state/category, or if full training fails (e.g. environment issues).

1. Open a terminal in the **project root** (`Indian_Gov_Schemes`).
2. Run:
   ```bash
   python -m model_training.build_metadata_only
   ```
3. Optional: limit how many schemes to process (e.g. for a quick test):
   ```bash
   MAX_SCHEMES=500 python -m model_training.build_metadata_only
   ```

**Output:**  
- `model_output/schemes_metadata.json` — one entry per scheme with extracted eligibility (categories, area, gender, age, income) and, when found, a scheme/official URL (e.g. gov.in / nic.in).

The Flask app will use this file to filter schemes by your profile when no full model is present.

---

### Option B: Full model (TF-IDF + filter + ranking)

This builds both metadata and a trained model used for better ranking.

1. Open a terminal in the **project root**.
2. Run:
   ```bash
   python -m model_training.run_training
   ```
3. Optional: train on a subset for faster runs:
   ```bash
   MAX_SCHEMES=600 python -m model_training.run_training
   ```

**What it does:**

1. **Load dataset** — Reads all `.txt` files from `dataset/` (or up to `MAX_SCHEMES`).
2. **Build metadata** — Extracts eligibility from text using keyword rules (e.g. farmer, women, BPL, rural, age, income).
3. **Train** — Builds TF-IDF on scheme text, saves a filter + ranking model.
4. **Save** — Writes:
   - `model_output/scheme_model.pkl` (via joblib: vectorizer + scheme list; TF-IDF recomputed at predict time)
   - `model_output/schemes_metadata.json` (eligibility + optional scheme URL)
5. **Evaluate** — Prints a simple coverage metric (share of random user profiles that get at least one scheme).

**Output:**  
- `model_output/scheme_model.pkl`  
- `model_output/schemes_metadata.json`

---

## What Gets Trained

| Component        | Purpose |
|-----------------|--------|
| **Eligibility metadata** | Extracted from each scheme’s text (categories, area, gender, age range, income). Used to filter schemes by user profile. Optional **scheme/official URL** is also extracted when present. |
| **TF-IDF vectorizer**   | Converts scheme text into vectors for similarity. |
| **Scheme list**         | Stored with the model so the app can return scheme name, state, text, eligibility, and link. |

The app uses **user inputs** (state, gender, category, area urban/rural, include central schemes) to:

1. Filter schemes by eligibility (and state).
2. Rank remaining schemes by similarity to the user profile (when full model is loaded) or by metadata only.
3. Return top N schemes.

---

## Troubleshooting

- **“No module named model_training”** — Run commands from the **project root**, not from inside `model_training/`.
- **Segfault / exit code 139** — Try **Option A** (metadata only); the app still works with `schemes_metadata.json`.
- **Out of memory** — Use `MAX_SCHEMES=400` (or similar) to limit the number of schemes.
- **Accuracy** — For better matching, extend keyword rules in `model_training/config.py` (e.g. under `ELIGIBILITY_KEYWORDS`).

---

## After Training

Once `model_output/schemes_metadata.json` (and optionally `scheme_model.pkl`) exists, you can run the Flask app and use “Find schemes” with your profile. See **Guide 2: How to Run the Project** for run instructions.
