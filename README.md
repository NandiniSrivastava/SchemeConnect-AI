# Indian Government Schemes — Flask App

Predict applicable Indian government schemes by profile (state, gender, category, urban/rural, and whether to include central schemes). Uses a trained model + dataset, with ChatGPT for scheme details and rectification. **UPES Major Project** — Government of India–style portal with tricolor theme and official branding.

**Documentation:** See the **[documents/user_guides/](documents/user_guides/)** folder for four guides:
- **[How to train the dataset](documents/user_guides/01-how-to-train-the-dataset.md)**
- **[How to run the project](documents/user_guides/02-how-to-run-the-project.md)**
- **[How we built this project](documents/user_guides/03-how-we-built-this-project.md)** (includes [datasource reference](https://www.kaggle.com/code/arbazdevhive/iitdelhi/notebook))
- **[About the model we use](documents/user_guides/04-about-the-model.md)** (TF-IDF + cosine similarity, not Random Forest)

## Setup

1. **Install dependencies**
   ```bash
   pip install -r requirenments.txt
   ```

2. **Build metadata / train the model** (required before prediction)
   - **Option A — Metadata only** (no sklearn; if full training crashes):
     ```bash
     python -m model_training.build_metadata_only
     ```
     Creates only `model_output/schemes_metadata.json`. The app will filter by state/category from this.
   - **Option B — Full model** (TF-IDF + filter + accuracy check):
     ```bash
     python -m model_training.run_training
     ```
     Creates `model_output/scheme_model.pkl` and `model_output/schemes_metadata.json`.
   For a quicker test: `MAX_SCHEMES=400 python -m model_training.run_training`

3. **OpenAI API key** (for scheme details and rectification)
   - Put your key in `test_local/.env`:
     ```
     OPENAI_API_KEY=sk-proj-...
     ```
   - The app loads this automatically.

4. **Run the Flask app**
   ```bash
   python app.py
   ```
   Open http://127.0.0.1:5000

## Features

- **Find schemes**: Form with **State/UT**, **Gender**, **Category**, **Area (Urban/Rural)**, and **Include Central schemes** toggle. If Gender is Female, Category is set to Women automatically. Predicts applicable schemes from the trained model (or metadata-only fallback).
- **Scheme details**: Click a scheme → fixed, scrollable panel shows GPT-enriched summary. **Search on Google** link uses a short GPT-generated query; **Official site** link shown when a scheme URL is available.
- **Rectification**: Before showing results, scheme text is passed through ChatGPT to suggest updates.
- **List of Government Schemes**: "List of Schemes" page shows schemes scraped from the [Wikipedia list](https://en.wikipedia.org/wiki/List_of_schemes_of_the_government_of_India) (name, type, ministry, year, sector, summary, Wikipedia link).
- **About** and **How it Works**: Dedicated pages describing the portal and usage; footer includes UPES Major Project disclaimer.
- **UI**: Government of India–style branding with tricolor strips, Ashoka Chakra and National Emblem in the header, white professional theme, and Hindi marquee.

## Project layout

- `model_training/` — Training only:
  - `load_dataset.py` — Load `.txt` from `dataset/`
  - `build_metadata.py` — Extract eligibility (keywords) and scheme/official URLs
  - `train_model.py` — Filter + TF-IDF ranking, save model (joblib)
  - `run_training.py` — Run pipeline and evaluate
  - `build_metadata_only.py` — Generate only `schemes_metadata.json` (no sklearn)
- `model_output/` — Generated after training: `scheme_model.pkl`, `schemes_metadata.json`
- `dataset/` — State-wise scheme `.txt` files
- `app.py` — Flask app: /, /new-schemes, /about, /how-it-works; APIs: predict, scheme-details, new-schemes
- `templates/` — HTML (base, index, new_schemes, about, how_it_works)
- `static/` — CSS, JS, images (e.g. emblem logo)
- `test_local/.env` — OpenAI API key (not committed)

## Accuracy

After training, the script prints a simple coverage metric (share of random user profiles that get at least one scheme). For better accuracy, add more eligibility keywords in `model_training/config.py` or use GPT to extract eligibility from scheme text during training.
