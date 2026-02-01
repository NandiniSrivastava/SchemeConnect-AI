# Guide 4: About the Model We Use

This guide explains **which model** powers scheme recommendations in this project and how it works.

---

## Summary: What We Use (and What We Don’t)

| Component | Used? | Role |
|-----------|-------|------|
| **TF-IDF** | Yes | Converts scheme text into numerical vectors for similarity. |
| **Cosine similarity** | Yes | Ranks schemes by how similar they are to the user profile text. |
| **Rule-based eligibility filter** | Yes | Filters schemes by state, category, area, gender (no ML here). |
| **Random Forest** | No | Not used. |
| **Other classifiers** (e.g. SVM, neural nets) | No | Not used. |

We do **not** use Random Forest or any classification model. The “model” is **TF-IDF + cosine similarity + eligibility rules**.

---

## 1. TF-IDF (Term Frequency–Inverse Document Frequency)

### What it is

- **TF-IDF** is a way to turn text into numbers so a computer can compare documents.
- Each scheme’s text (name + description) is turned into a **vector** of numbers.
- Words that appear often in **one** scheme but rarely in **all** schemes get higher weight (they are more “characteristic” of that scheme).

### In this project

- **Library:** scikit-learn `TfidfVectorizer`
- **Input:** Scheme name + first ~3000 characters of scheme text
- **Settings:** `max_features=2000`, English stop words, unigrams and bigrams `(1, 2)`
- **Output:** A vector (list of numbers) per scheme. These vectors are used for **similarity**, not for classification.

### Why TF-IDF

- Simple, fast, and works well for “find schemes similar to this profile” without needing labelled training data.
- No need for a classifier like Random Forest; we only need **ranking by text similarity**.

---

## 2. Cosine Similarity

### What it is

- **Cosine similarity** measures how “aligned” two vectors are (from 0 to 1).
- **1** = same direction (very similar text).
- **0** = unrelated (no shared important terms).

### In this project

- We build a **query vector** from the user’s profile (state, category, area, gender, etc. turned into text).
- We compare this query vector to **every scheme’s TF-IDF vector** using cosine similarity.
- Schemes with **higher** cosine similarity to the query are ranked **higher**.

### Why cosine similarity

- Standard and robust for text vectors from TF-IDF.
- Gives a clear “relevance” score for ranking; we don’t need a yes/no classifier.

---

## 3. Rule-Based Eligibility Filter

### What it is

- Before any TF-IDF ranking, we **filter** schemes by hard rules.
- Rules use **metadata** extracted from scheme text (e.g. keywords for category, area, gender) in `model_training/build_metadata.py`.

### Rules applied

| Rule | Meaning |
|------|--------|
| **State** | Only schemes for the user’s state (or “central”) are kept. |
| **Category** | If user chose e.g. “Farmer”, only schemes that have that category in metadata are kept. |
| **Area** | If user chose Urban/Rural, only schemes for that area (or “both”) are kept. |
| **Gender** | If user chose Female/Male, only schemes that allow that gender (or “any”) are kept. |
| **Include central** | User can include or exclude central-government schemes. |

This part is **not** machine learning; it’s **if/else logic** on metadata.

---

## 4. End-to-End Pipeline

```
User profile (state, category, area, gender, include_central)
        │
        ▼
┌───────────────────────────────────────┐
│  1. Rule-based eligibility filter     │  ← No ML, just metadata rules
│     (state, category, area, gender)    │
└───────────────────────────────────────┘
        │
        ▼  (only schemes that pass the filter)
┌───────────────────────────────────────┐
│  2. Build query text from user profile │
│  3. TF-IDF: query → vector            │
│  4. Cosine similarity: query vs each  │
│     scheme’s TF-IDF vector            │
│  5. Rank by similarity (highest first)│
└───────────────────────────────────────┘
        │
        ▼
   Top-N scheme list (e.g. top 20)
```

So:

1. **Filter** by eligibility (rules).
2. **Rank** by text similarity (TF-IDF + cosine similarity).

---

## 5. What Is Stored (Model Artifacts)

| File | Contents |
|------|----------|
| `scheme_model.pkl` | **Vectorizer** (TF-IDF), **scheme list**, and **scheme texts**. TF-IDF matrix is recomputed at predict time to save memory. |
| `schemes_metadata.json` | Per-scheme **metadata** (state, category, area, gender, etc.) used for the rule-based filter. |

When the full model is not available, the app can still work using **only** `schemes_metadata.json` (filter only, no TF-IDF ranking).

---

## 6. Quick Reference

- **Model type:** Information retrieval / similarity ranking (TF-IDF + cosine similarity), **not** a classification model.
- **Not used:** Random Forest, SVM, neural networks, or any other classifier.
- **Libraries:** scikit-learn (`TfidfVectorizer`, `cosine_similarity`).
- **Code:** `model_training/train_model.py` (training), prediction logic in `app.py` (using the same vectorizer and similarity idea).

For **how to train** this model, see **[01-how-to-train-the-dataset.md](01-how-to-train-the-dataset.md)**. For **architecture and design**, see **[03-how-we-built-this-project.md](03-how-we-built-this-project.md)**.
