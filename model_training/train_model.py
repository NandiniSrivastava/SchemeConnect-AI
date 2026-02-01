"""Train scheme recommendation model: filter by eligibility + TF-IDF ranking."""
import json
import os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
try:
    from .config import MODEL_PATH, METADATA_PATH, OUTPUT_DIR, VECTORIZER_PATH
    from .load_dataset import load_all_schemes
    from .build_metadata import build_schemes_metadata
except ImportError:
    from config import MODEL_PATH, METADATA_PATH, OUTPUT_DIR, VECTORIZER_PATH
    from load_dataset import load_all_schemes
    from build_metadata import build_schemes_metadata

try:
    import joblib
except ImportError:
    joblib = None


def normalize_user_input(user):
    """Normalize user dict: state_slug, category, area, gender, include_central. Age removed per user request."""
    state_slug = (user.get("state") or "").strip().lower().replace(" ", "-")
    category = (user.get("category") or "general").strip().lower()
    area = (user.get("urban_rural") or "both").strip().lower()
    if area not in ("urban", "rural", "both"):
        area = "both"
    gender = (user.get("sex") or "any").strip().lower()
    if gender not in ("male", "female", "any"):
        gender = "any"
    include_central = user.get("include_central")
    if include_central is None:
        include_central = True
    if isinstance(include_central, str):
        include_central = include_central.strip().lower() in ("true", "1", "yes", "on")
    return {
        "state_slug": state_slug or "central",
        "category": category,
        "area": area,
        "gender": gender,
        "include_central": bool(include_central),
    }


def scheme_matches_user(scheme_eligibility, user_norm):
    """Return True if scheme eligibility matches user profile."""
    el = scheme_eligibility
    u = user_norm
    # State: strict — only scheme's state or central.
    scheme_state = (el.get("state_slug") or "central").strip().lower()
    user_state = (u.get("state_slug") or "").strip().lower()
    if user_state and user_state != "central":
        if scheme_state != "central" and scheme_state != user_state:
            return False
    # Category: strict — when user selects a specific category (e.g. farmer), only show schemes that have that category.
    # Do NOT show schemes that only have "general" when user chose farmer/student/women etc.
    user_cat = (u.get("category") or "").strip().lower()
    if user_cat and user_cat not in ("general", "any"):
        scheme_cats = [c.strip().lower() for c in (el.get("categories") or [])]
        if user_cat not in scheme_cats:
            return False
    # Area: strict — when user selects Urban/Rural, only show schemes for that area or "both".
    user_area = (u.get("area") or "both").strip().lower()
    if user_area and user_area != "both":
        scheme_area = (el.get("area") or "both").strip().lower()
        if scheme_area != "both" and scheme_area != user_area:
            return False
    # Gender: strict — when user selects Female, only schemes for female/women/any; when Male, only male/men/any.
    user_gender = (u.get("gender") or "any").strip().lower()
    if user_gender and user_gender not in ("any", ""):
        scheme_genders = [g.strip().lower() for g in (el.get("gender") or [])]
        if not scheme_genders:
            scheme_genders = ["any"]  # treat missing as "any"
        if "any" not in scheme_genders:
            if user_gender == "female":
                if "female" not in scheme_genders and "women" not in scheme_genders:
                    return False
            elif user_gender == "male":
                if "male" not in scheme_genders and "men" not in scheme_genders:
                    return False
            else:
                if user_gender not in scheme_genders:
                    return False
    # Age filter removed per user request
    return True


def train(schemes_list, save=True):
    """
    Build metadata, TF-IDF on scheme text, save model + metadata.
    Model is a dict: {vectorizer, scheme_texts, scheme_list_with_eligibility}.
    """
    schemes = build_schemes_metadata(schemes_list)
    # Add state_slug to eligibility for filtering
    for s in schemes:
        s["eligibility"]["state_slug"] = s["state_slug"]

    texts = [s["name"] + " " + (s.get("text", "")[:3000]) for s in schemes]
    # Smaller max_features to reduce memory and pickle size (avoids segfault on some systems)
    vectorizer = TfidfVectorizer(max_features=2000, stop_words="english", ngram_range=(1, 2))
    X = vectorizer.fit_transform(texts)

    # Store vectorizer + schemes + texts; do NOT store tfidf_matrix (recomputed at predict/load)
    model_data = {
        "vectorizer": vectorizer,
        "schemes": schemes,
        "scheme_texts": texts,
    }

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    if save:
        _save_model(model_data, vectorizer)
        # Metadata for Flask (no heavy objects)
        meta_export = []
        for s in schemes:
            meta_export.append({
                "id": s["id"],
                "state": s["state"],
                "state_slug": s["state_slug"],
                "name": s["name"],
                "text": s["text"],
                "eligibility": s["eligibility"],
                "link": s.get("link"),
            })
        with open(METADATA_PATH, "w", encoding="utf-8") as f:
            json.dump(meta_export, f, ensure_ascii=False, indent=2)

    return model_data, schemes


def _save_model(model_data, vectorizer):
    """Save model using joblib (more stable than pickle for sklearn objects)."""
    if joblib is not None:
        joblib.dump(model_data, MODEL_PATH)
        joblib.dump(vectorizer, VECTORIZER_PATH)
    else:
        import pickle
        with open(MODEL_PATH, "wb") as f:
            pickle.dump(model_data, f)
        with open(VECTORIZER_PATH, "wb") as f:
            pickle.dump(vectorizer, f)


def predict(model_data, user, top_k=20):
    """
    Given user dict (sex, category, state, urban_rural, include_central),
    return list of top_k applicable scheme dicts (with id, name, state, text, eligibility).
    """
    user_norm = normalize_user_input(user)
    schemes = model_data["schemes"]
    vectorizer = model_data["vectorizer"]
    # Recompute TF-IDF matrix if not stored (saves memory and avoids pickle issues)
    tfidf_matrix = model_data.get("tfidf_matrix")
    if tfidf_matrix is None and "scheme_texts" in model_data:
        tfidf_matrix = vectorizer.transform(model_data["scheme_texts"])
        model_data["tfidf_matrix"] = tfidf_matrix

    # 1) First filter by STATE: user's state only, or user's state + central (toggle)
    user_state = (user_norm.get("state_slug") or "").strip().lower()
    include_central = user_norm.get("include_central", True)
    if user_state and user_state != "central":
        if include_central:
            state_filtered = [s for s in schemes if (s.get("state_slug") or "").strip().lower() in (user_state, "central")]
        else:
            state_filtered = [s for s in schemes if (s.get("state_slug") or "").strip().lower() == user_state]
    else:
        state_filtered = schemes  # "Central (All India)" selected — show all
    if not state_filtered:
        state_filtered = schemes  # fallback if no match

    # 2) Then filter by eligibility (category, area, gender, age, income)
    matching = []
    for s in state_filtered:
        if scheme_matches_user(s["eligibility"], user_norm):
            matching.append(s)

    if not matching:
        # Do not fall back to state-only when user selected specific category/area/gender — respect filters.
        return []

    # 3) Rank by query similarity
    query_parts = [user_norm["category"], user_norm["area"], user_norm["gender"]]
    query_text = " ".join(query_parts)
    q_vec = vectorizer.transform([query_text])
    sim = cosine_similarity(q_vec, tfidf_matrix).ravel()
    id_to_sim = {s["id"]: sim[i] for i, s in enumerate(schemes)}
    matching.sort(key=lambda s: id_to_sim.get(s["id"], 0), reverse=True)
    return matching[:top_k]


def evaluate_accuracy(model_data, schemes, sample_size=50):
    """Simple evaluation: for random user profiles, check that we return schemes (coverage)."""
    import random
    random.seed(42)
    states = list(set(s["state_slug"] for s in schemes))
    categories = ["farmer", "women", "student", "bpl", "general"]
    areas = ["urban", "rural", "both"]
    genders = ["male", "female", "any"]
    hits = 0
    for _ in range(sample_size):
        user = {
            "state": random.choice(states),
            "category": random.choice(categories),
            "urban_rural": random.choice(areas),
            "sex": random.choice(genders),
        }
        pred = predict(model_data, user, top_k=10)
        if pred:
            hits += 1
    return hits / sample_size if sample_size else 0
