# Guide 2: How to Run the Project

This guide explains how to run the Indian Government Schemes Flask application on your machine.

---

## Prerequisites

1. **Python 3.8+** (3.11 recommended)
2. **Trained dataset** — At least metadata must be built (see **Guide 1: How to Train the Dataset**).
3. **OpenAI API key** (optional but recommended) — For scheme details and rectification via ChatGPT.

---

## Step 1: Install Dependencies

From the **project root** (`Indian_Gov_Schemes`):

```bash
pip install -r requirenments.txt
```

This installs Flask, Flask-CORS, python-dotenv, openai, requests, scikit-learn, beautifulsoup4, feedparser, and related packages.

---

## Step 2: Build Metadata (if not done already)

You need `model_output/schemes_metadata.json` before the app can show predicted schemes.

- **Metadata only:**  
  ```bash
  python -m model_training.build_metadata_only
  ```
- **Full model:**  
  ```bash
  python -m model_training.run_training
  ```

See **Guide 1** for details.

---

## Step 3: Configure OpenAI Key (optional)

For **scheme details** (enriched by ChatGPT) and **rectification** of scheme text:

1. Create or edit `test_local/.env`.
2. Add:
   ```
   OPENAI_API_KEY=sk-proj-your-key-here
   ```
   The app looks for `OPENAI_API_KEY` first, then `OPENAI_API_KEY_LOCAL`.

The app loads this file automatically. If no key is set, scheme details will fall back to the raw text from the dataset.

---

## Step 4: Start the Flask App

From the **project root**:

```bash
python app.py
```

You should see something like:

```
 * Running on http://127.0.0.1:5000
 * Debug mode: on
```

---

## Step 5: Use the Application

1. **Open in browser:**  
   http://127.0.0.1:5000

2. **Find schemes**
   - Fill the form: **State/UT**, **Gender**, **Category**, **Area (Urban/Rural)**, and **Include Central schemes** (toggle). If you select **Female** for Gender, Category is set to **Women** automatically.
   - Click **Find schemes**.
   - Click a scheme in the list to see **details** in the fixed scrollable panel on the right. You get a GPT-enriched summary, a **Search on Google** link (short GPT-generated query), and an **Official site** link when a scheme URL is available (uses ChatGPT if the key is set).

3. **List of Government Schemes**
   - Go to **List of Schemes** in the nav.
   - View schemes scraped from the [Wikipedia list](https://en.wikipedia.org/wiki/List_of_schemes_of_the_government_of_India) (name, type, ministry, year, sector, summary, Wikipedia link).

4. **About** and **How it Works**
   - Use the nav to open **About** (portal purpose, UPES Major Project) and **How it Works** (step-by-step guide and data sources).

---

## Port and Debug

- **Port:** Default is **5000**. To change it, edit the last line in `app.py`:
  ```python
  app.run(port=5000, debug=True)
  ```
  e.g. set `port=8080` if 5000 is in use.

- **Debug:** `debug=True` enables auto-reload on code changes. Set to `False` in production.

---

## Quick Reference

| Task              | Command |
|-------------------|--------|
| Install deps      | `pip install -r requirenments.txt` |
| Build metadata    | `python -m model_training.build_metadata_only` |
| Full training     | `python -m model_training.run_training` |
| Run app           | `python app.py` |
| Open app          | http://127.0.0.1:5000 |

---

## Troubleshooting

- **“No schemes found”** — Ensure `model_output/schemes_metadata.json` exists (run Guide 1).
- **Scheme details not loading** — Check `test_local/.env` and that `OPENAI_API_KEY` is valid (see `test_local/check_openai_key.py`).
- **List of Schemes empty** — The page fetches from Wikipedia; enable network access and refresh. Check firewall/proxy if behind a corporate network.
