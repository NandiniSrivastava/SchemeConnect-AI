# Indian Government Welfare Schemes Portal: A Recommendation System Using TF-IDF and Rule-Based Filtering

**UPES Major Project**

**Document:** Project Report  
**Version:** 1.0

---

## Table of Contents

1. [Title](#1-title)
2. [Abstract](#2-abstract)
3. [Problem Statement](#3-problem-statement)
4. [Objectives](#4-objectives)
5. [Literature Review](#5-literature-review)
6. [Methodology](#6-methodology)
7. [Tech Stack](#7-tech-stack)
8. [How the Solution Addresses the Issue](#8-how-the-solution-addresses-the-issue)
9. [SWOT Analysis](#9-swot-analysis)
10. [Model / Algorithm Used](#10-model--algorithm-used)
11. [Conclusions](#11-conclusions)
12. [Future Work](#12-future-work)
13. [References](#13-references)
14. [Acknowledgments](#14-acknowledgments)

---

## 1. Title

**Indian Government Welfare Schemes Portal: A Web-Based Recommendation System for Citizen-Centric Scheme Discovery Using TF-IDF, Cosine Similarity, and Rule-Based Eligibility Filtering**

---

## 2. Abstract

Citizens often struggle to discover which government welfare schemes they are eligible for, due to the large number of central and state schemes and scattered information. This project presents a **Welfare Schemes Portal**—a web application that recommends Indian government schemes based on user profile (state, gender, category, and area urban/rural). The system uses a **TF-IDF (Term Frequency–Inverse Document Frequency)** vectorizer and **cosine similarity** for text-based ranking, combined with a **rule-based eligibility filter** that applies state, category, area, and gender constraints. A **metadata-only fallback** ensures the application works even when full model training is not possible. The portal is built with **Flask**, features a Government of India–style UI (tricolor theme, official branding), and integrates **OpenAI GPT** for scheme summary enrichment and rectification. The dataset is derived from state-wise and central scheme documents (IIT Delhi / Kaggle). The project demonstrates a lightweight, interpretable approach to scheme recommendation without using classifiers such as Random Forest, and serves as a **UPES Major Project** for academic submission.

**Keywords:** Government schemes, recommendation system, TF-IDF, cosine similarity, eligibility filtering, Flask, OpenAI GPT, welfare portal, citizen-centric.

---

## 3. Problem Statement

- **Information overload:** The Government of India and state governments run hundreds of welfare schemes. Citizens find it difficult to identify which schemes apply to them.
- **Scattered sources:** Scheme information is spread across ministry websites, state portals, and circulars. There is no single, profile-aware interface for discovery.
- **Eligibility ambiguity:** Eligibility criteria (state, category, gender, area, income, etc.) are described in natural language. Citizens often miss schemes they qualify for or waste time on ineligible ones.
- **Access and awareness:** Especially in rural and semi-urban areas, awareness of schemes remains low. A simple, web-based tool that asks a few profile questions and returns relevant schemes can improve access.
- **Accuracy and freshness:** Scheme details change over time. Users need both relevant recommendations and a nudge to verify information from official sources.

The project addresses these issues by building a **single portal** where users enter their profile (state, gender, category, urban/rural, and whether to include central schemes) and receive a **ranked list of applicable schemes** with enriched summaries and links to search or official sources.

---

## 4. Objectives

| # | Objective | Description |
|---|-----------|-------------|
| 1 | **Profile-based recommendation** | Recommend government schemes based on user inputs: state/UT, gender, category, area (urban/rural), and include/exclude central schemes. |
| 2 | **Eligibility-aware filtering** | Filter schemes using rule-based logic on extracted metadata (state, category, area, gender) so that only eligible schemes are shown. |
| 3 | **Relevance ranking** | Rank filtered schemes by text similarity (TF-IDF + cosine similarity) so that the most relevant schemes appear first. |
| 4 | **Usable web interface** | Provide a web application (Flask) with a Government of India–style UI, accessible on standard browsers. |
| 5 | **Enriched scheme details** | Use GPT to generate structured summaries (what it is, eligibility, benefits, how to apply) and a short Google search query for each scheme. |
| 6 | **Rectification and awareness** | Pass scheme text through GPT to suggest verification from official sources, improving awareness of possible updates. |
| 7 | **Robustness** | Support a metadata-only mode (no ML model) so the app works even when full training fails (e.g. environment issues). |
| 8 | **Additional discovery** | Offer a "List of Government Schemes" page (Wikipedia-sourced) for users who want to browse all schemes. |

---

## 5. Literature Review

- **Government scheme portals:** Various government portals (e.g. National Portal of India, state e-governance sites) list schemes but rarely offer **personalized recommendation** based on citizen profile. This project fills that gap with a profile-driven recommendation flow.

- **Recommendation systems:** Classical approaches include collaborative filtering, content-based filtering, and hybrid methods. For **unstructured text** and **no explicit ratings**, **content-based** methods using **TF-IDF** and **cosine similarity** are well established in information retrieval and have been used for document similarity and recommendation (e.g. in search engines and news recommendation).

- **TF-IDF and text similarity:** TF-IDF weights terms by their importance in a document relative to the corpus. Cosine similarity between TF-IDF vectors is a standard way to rank documents by relevance to a query. This project uses the same idea: the "query" is derived from the user profile (state, category, area, gender), and schemes are ranked by similarity to that query.

- **Eligibility and rules:** Many welfare systems use **rule-based eligibility engines** (e.g. in social security and tax systems). This project combines **keyword-extracted metadata** (from scheme text) with **explicit rules** (state, category, area, gender) to filter schemes before ranking—aligning with practices in rule-based decision support.

- **LLMs for enrichment:** Large language models (e.g. OpenAI GPT) are increasingly used to summarize and structure text. This project uses GPT for (1) **scheme summary enrichment** and (2) **rectification** (suggesting users check official sources), without using GPT for the core recommendation logic, which remains TF-IDF + rules for transparency and control.

- **Datasets:** The project uses a **Kaggle dataset** (IIT Delhi – Indian Government Schemes) of state-wise and central scheme documents in text form, providing a realistic corpus for training and evaluation.

---

## 6. Methodology

### 6.1 Data Pipeline

1. **Dataset:** State-wise and central scheme `.txt` files under `dataset/` (one folder per state/UT; multiple `.txt` files per folder). Source: IIT Delhi / Kaggle.
2. **Loading:** `load_dataset.py` scans folders, reads each `.txt`, infers scheme name from the first meaningful lines, and builds a list of `{id, state, state_slug, name, text, filepath}`.
3. **Metadata extraction:** `build_metadata.py` applies **keyword rules** on scheme text to infer:
   - Categories (e.g. farmer, women, student, BPL, SC/ST, senior citizen).
   - Area (rural / urban / both).
   - Gender (male / female / any).
   - Age and income when mentioned.
   - Scheme/official URL when present (e.g. gov.in, nic.in).
4. **Training:** `train_model.py` builds a **TF-IDF vectorizer** on scheme name + text (max 3000 chars per scheme), stores vectorizer + scheme list + texts. TF-IDF matrix is **recomputed at predict time** to save memory. Metadata (with eligibility and state_slug) is exported to `schemes_metadata.json`.
5. **Fallback:** `build_metadata_only.py` generates only `schemes_metadata.json` (no scikit-learn), so the app can run with **filter-only** behavior when the full model is unavailable.

### 6.2 Recommendation Pipeline (At Runtime)

1. **User input:** State/UT, gender, category, area (urban/rural), include central schemes (toggle).
2. **Normalization:** Inputs are normalized (state_slug, category, area, gender, include_central).
3. **Eligibility filter:** For each scheme, `scheme_matches_user()` applies:
   - State: scheme must be for user’s state or central (and central included if flag set).
   - Category: if user chose a specific category (e.g. farmer), scheme must list that category.
   - Area: if user chose urban/rural, scheme must be for that area or "both".
   - Gender: if user chose female/male, scheme must allow that gender or "any".
4. **Ranking:** Among schemes that pass the filter:
   - Build a **query string** from user profile.
   - Transform query with the **same TF-IDF vectorizer**.
   - Compute **cosine similarity** between query vector and each scheme’s TF-IDF vector.
   - Return top-N schemes (e.g. 20) ordered by similarity.
5. **Post-processing:** Each scheme’s text is optionally **rectified** via GPT (suggest checking official source). Scheme **link** (from metadata or extracted from text) is attached. Front end calls **scheme-details** API for GPT summary and Google search query.

### 6.3 Application Architecture

- **Backend:** Flask app (`app.py`) with routes: `/` (find schemes), `/new-schemes` (list of schemes), `/about`, `/how-it-works`; APIs: `/api/predict`, `/api/scheme-details`, `/api/new-schemes`.
- **Front end:** Jinja2 templates (base, index, new_schemes, about, how_it_works), CSS (white theme, tricolor accents), JavaScript for form and details panel.
- **External:** OpenAI API (from `test_local/.env`) for scheme details and rectification; Wikipedia scraping for the "List of Government Schemes" page.

---

## 7. Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Backend** | Python 3.8+ | Runtime |
| **Web framework** | Flask 2.3+ | Routes, APIs, templates |
| **CORS** | Flask-CORS | API access from front end |
| **Config** | python-dotenv | Load OpenAI key from `test_local/.env` |
| **ML / IR** | scikit-learn | TfidfVectorizer, cosine_similarity |
| **Persistence** | joblib | Save/load model (vectorizer + scheme list) |
| **LLM** | OpenAI API (openai 0.27.8) | Scheme summary, rectification, search query |
| **Data** | JSON | schemes_metadata.json |
| **Scraping** | requests, BeautifulSoup4 | Wikipedia scheme list |
| **Front end** | HTML, CSS, JavaScript | Templates, styling, interactivity |
| **Data source** | Kaggle (IIT Delhi) | State-wise scheme `.txt` files |

**Development:** Standard Python environment; no database required for core recommendation (file-based model and metadata).

---

## 8. How the Solution Addresses the Issue

| Problem | How the solution addresses it |
|--------|--------------------------------|
| **Information overload** | Single portal with **profile-based filtering** and **ranking** so users see only a short, relevant list (e.g. top 20 schemes). |
| **Scattered sources** | One place to enter profile and get recommendations; **official link** and **Search on Google** (GPT-generated query) help users reach authoritative sources. |
| **Eligibility ambiguity** | **Rule-based filter** and **keyword-extracted metadata** ensure only schemes matching state, category, area, and gender are shown; **GPT summary** clarifies eligibility in plain language. |
| **Access and awareness** | Web-based, browser-accessible UI with Government of India–style branding; **About** and **How it Works** pages explain usage; **rectification** prompts users to verify with official sources. |
| **Accuracy and freshness** | GPT **rectification** step and **links** to official/search encourage users to confirm current information; **List of Schemes** (Wikipedia) provides an additional discovery channel. |
| **Robustness** | **Metadata-only fallback** allows the app to run even when the full TF-IDF model cannot be trained (e.g. sklearn/env issues), ensuring basic filtering remains available. |

---

## 9. SWOT Analysis

| Dimension | Analysis |
|-----------|----------|
| **Strengths** | Simple, interpretable model (TF-IDF + rules); no need for labelled data or complex ML; fast ranking; metadata-only fallback; GPT enrichment improves usability; single portal for profile-based discovery; Government of India–style UI for trust and recognition. |
| **Weaknesses** | Keyword-based eligibility can miss or misclassify schemes; TF-IDF does not capture deep semantics; dependency on OpenAI API for enrichment; dataset may be outdated; no user feedback loop for improving recommendations. |
| **Opportunities** | Integrate more states/schemes; use GPT or NER for better eligibility extraction during training; add filters (e.g. language, department); deploy on government or academic cloud; gather usage analytics to refine ranking. |
| **Threats** | Scheme information changes frequently; scraping and API policies may change; OpenAI cost and availability; low awareness of the portal unless promoted. |

---

## 10. Model / Algorithm Used

The project **does not** use Random Forest or any classification model. The recommendation logic uses the following.

### 10.1 TF-IDF (Term Frequency–Inverse Document Frequency)

- **Role:** Convert scheme text (name + description) into numerical vectors.
- **Implementation:** scikit-learn `TfidfVectorizer` with `max_features=2000`, English stop words, and n-grams `(1, 2)`.
- **Input per scheme:** Scheme name + first ~3000 characters of scheme text.
- **Output:** A TF-IDF vector per scheme; the matrix is recomputed at predict time to reduce stored model size and memory.

### 10.2 Cosine Similarity

- **Role:** Rank schemes by similarity to a query derived from the user profile.
- **Implementation:** scikit-learn `cosine_similarity` between the query TF-IDF vector and each scheme’s TF-IDF vector.
- **Result:** Schemes with higher cosine similarity to the query are ranked higher and returned as top-N.

### 10.3 Rule-Based Eligibility Filter

- **Role:** Before ranking, restrict to schemes that match the user’s state, category, area, and gender.
- **Implementation:** Logic in `scheme_matches_user()` using metadata from `build_metadata.py` (keyword-extracted categories, area, gender, state_slug).
- **Not ML:** Pure if/else rules on metadata; no classifier (no Random Forest, SVM, or neural network).

### 10.4 Pipeline Summary

```
User profile → Normalize → Eligibility filter (rules) → Query text → TF-IDF → Cosine similarity → Top-N schemes
```

**Model artifacts:** `scheme_model.pkl` (vectorizer, scheme list, scheme texts); `schemes_metadata.json` (per-scheme metadata for filtering). For more detail, see **documents/user_guides/04-about-the-model.md**.

---

## 11. Conclusions

- The **Welfare Schemes Portal** successfully delivers a **profile-based recommendation** of Indian government schemes using **TF-IDF**, **cosine similarity**, and **rule-based eligibility filtering**, without using Random Forest or any other classifier.
- The combination of **filter-then-rank** ensures that only eligible schemes are shown and that the order reflects relevance to the user’s profile.
- The **metadata-only fallback** increases robustness when the full model cannot be trained.
- **GPT integration** improves usability through structured summaries, search queries, and rectification prompts, while the core recommendation remains transparent and controllable.
- The **Government of India–style UI** and **About / How it Works** pages make the portal suitable as a **UPES Major Project** and as a proof-of-concept for citizen-centric scheme discovery.
- **Limitations** include reliance on keyword-based eligibility, possible dataset staleness, and API dependency for enrichment. **Future work** can focus on better eligibility extraction, more data sources, and optional user feedback to refine ranking.

---

## 12. Future Work

- **Eligibility extraction:** Use GPT or NER to extract eligibility from scheme text during training instead of (or in addition to) keyword rules.
- **More states and schemes:** Expand the dataset and keep metadata updated from official portals.
- **User feedback:** Allow users to mark schemes as relevant/not relevant and use this signal to improve ranking (e.g. learning to rank or re-ranking).
- **Localization:** Support multiple languages for UI and scheme summaries.
- **Deployment:** Deploy on a cloud or government-approved platform with proper security and availability.
- **Analytics:** Anonymous usage analytics to understand which profiles and schemes are most used and to tune the model.

---

## 13. References

1. IIT Delhi – Indian Government Schemes (Kaggle Notebook).  
   https://www.kaggle.com/code/arbazdevhive/iitdelhi/notebook

2. scikit-learn: TfidfVectorizer, cosine_similarity.  
   https://scikit-learn.org/stable/modules/feature_extraction.html#text-feature-extraction  
   https://scikit-learn.org/stable/modules/generated/sklearn.metrics.pairwise.cosine_similarity.html

3. Flask Documentation.  
   https://flask.palletsprojects.com/

4. List of schemes of the government of India (Wikipedia).  
   https://en.wikipedia.org/wiki/List_of_schemes_of_the_government_of_India

5. OpenAI API Documentation.  
   https://platform.openai.com/docs

---

## 14. Acknowledgments

- **Dataset:** IIT Delhi / Kaggle (arbazdevhive) for the Indian Government Schemes dataset.
- **Institution:** UPES (University of Petroleum and Energy Studies) for the Major Project framework.
- **Open source:** Flask, scikit-learn, and other libraries used in this project.

---

*End of Project Report*
