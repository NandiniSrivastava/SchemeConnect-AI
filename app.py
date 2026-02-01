"""
Flask app: Indian Government Schemes - Predict applicable schemes, GPT details, new schemes.
"""
import os
import sys
import json
import pickle
import random
from pathlib import Path

from flask import Flask, request, jsonify, render_template, make_response
from flask_cors import CORS
from dotenv import load_dotenv

# Load .env from test_local for OpenAI key
_env_path = Path(__file__).resolve().parent / "test_local" / ".env"
load_dotenv(_env_path)
load_dotenv()

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

# Paths
PROJECT_ROOT = Path(__file__).resolve().parent
MODEL_OUTPUT = PROJECT_ROOT / "model_output"
MODEL_PATH = MODEL_OUTPUT / "scheme_model.pkl"
METADATA_PATH = MODEL_OUTPUT / "schemes_metadata.json"

# Global model and metadata (lazy load)
_model_data = None
_metadata_list = None


def get_model_data():
    global _model_data
    if _model_data is not None:
        return _model_data
    if not MODEL_PATH.exists():
        return None
    try:
        import joblib
        _model_data = joblib.load(MODEL_PATH)
    except Exception:
        with open(MODEL_PATH, "rb") as f:
            _model_data = pickle.load(f)
    return _model_data


def get_metadata_list():
    global _metadata_list
    if _metadata_list is not None:
        return _metadata_list
    if not METADATA_PATH.exists():
        return []
    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        _metadata_list = json.load(f)
    return _metadata_list


def extract_link_from_text(text):
    """Extract first scheme/official link from text (fallback when metadata has no link)."""
    if not text:
        return None
    import re
    # Prefer gov.in / nic.in URLs
    urls = re.findall(r"https?://[^\s\)\]\"'\s<>]+", text)
    for u in urls:
        if re.search(r"\.(gov|nic)\.in", u, re.IGNORECASE):
            return u.strip().rstrip(".,;")
    if urls:
        return urls[0].strip().rstrip(".,;")
    m = re.search(r"([a-z0-9][a-z0-9.-]*\.(?:gov|nic)\.in[a-z0-9/.-]*)", text, re.IGNORECASE)
    if m:
        return "https://" + m.group(1).strip().rstrip(".,;")
    return None


def fix_scheme_display_name(name, text):
    """If stored name is boilerplate (e.g. 'Table of Contents'), derive a better name from text."""
    if not name or not isinstance(name, str):
        return name or "Scheme"
    lower = name.strip().lower()
    boilerplate = ("table of contents", "content source", "save as pdf", "read the complete")
    if lower in boilerplate or any(lower == b for b in boilerplate):
        # Take first line that looks like a scheme title (has Scheme/Yojana/Abhiyan or is a sentence)
        for line in (text or "").split("\n"):
            line = line.strip()
            if len(line) < 15 or "gov.in" in line[:60] or line.lower().startswith("http"):
                continue
            if any(skip in line.lower() for skip in boilerplate + ("adsbygoogle", "click here", "apply online")):
                continue
            if "scheme" in line.lower() or "yojana" in line.lower() or "abhiyan" in line.lower():
                return line[:150]
            if line and not line.lower().startswith("content source"):
                return line[:150]
        return name
    return name


def normalize_user(data):
    """Normalize form data to model input."""
    state = (data.get("state") or "").strip()
    state_slug = state.lower().replace(" ", "-") if state else "central"
    include_central = data.get("include_central")
    if include_central is None:
        include_central = True
    if isinstance(include_central, str):
        include_central = include_central.strip().lower() in ("true", "1", "yes", "on")
    return {
        "state": state_slug,
        "state_slug": state_slug,
        "category": (data.get("category") or "general").strip().lower(),
        "urban_rural": (data.get("urban_rural") or "both").strip().lower(),
        "sex": (data.get("sex") or "any").strip().lower(),
        "include_central": bool(include_central),
    }


def predict_schemes(user, top_k=20):
    """Use trained model (.pkl) when available; otherwise filter from metadata."""
    model_data = get_model_data()
    meta = get_metadata_list()
    if model_data is not None:
        try:
            from model_training.train_model import predict as model_predict, normalize_user_input
            return model_predict(model_data, user, top_k=top_k)
        except Exception as e:
            if os.environ.get("FLASK_DEBUG"):
                import traceback
                traceback.print_exc()
    # Fallback: strict state + category filter (same logic as model)
    if not meta:
        return []
    state_slug = (user.get("state_slug") or user.get("state") or "").strip().lower().replace(" ", "-")
    include_central = user.get("include_central", True)
    if isinstance(include_central, str):
        include_central = include_central.strip().lower() in ("true", "1", "yes", "on")
    if state_slug and state_slug != "central":
        if include_central:
            matching = [m for m in meta if (m.get("state_slug") or "").strip().lower() in (state_slug, "central")]
        else:
            matching = [m for m in meta if (m.get("state_slug") or "").strip().lower() == state_slug]
    else:
        matching = meta
    user_cat = (user.get("category") or "general").strip().lower()
    if user_cat and user_cat not in ("general", "any"):
        matching = [m for m in matching if user_cat in [c.strip().lower() for c in (m.get("eligibility") or {}).get("categories") or []]]
    user_area = (user.get("urban_rural") or "both").strip().lower()
    if user_area and user_area != "both":
        matching = [m for m in matching if ((m.get("eligibility") or {}).get("area") or "both").strip().lower() in (user_area, "both")]
    user_gender = (user.get("sex") or "any").strip().lower()
    if user_gender and user_gender not in ("any", ""):
        def _scheme_ok_gender(m):
            gs = [g.strip().lower() for g in (m.get("eligibility") or {}).get("gender") or []]
            if not gs:
                return True
            if "any" in gs:
                return True
            if user_gender == "female":
                return "female" in gs or "women" in gs
            if user_gender == "male":
                return "male" in gs or "men" in gs
            return user_gender in gs
        matching = [m for m in matching if _scheme_ok_gender(m)]
    if not matching:
        return []
    random.seed(str(user))
    return (matching if len(matching) <= top_k else random.sample(matching, top_k))[:top_k]


def get_openai_client():
    api_key = os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY_LOCAL")
    if not api_key:
        return None
    try:
        import openai
        openai.api_key = api_key
        return openai
    except Exception:
        return None


def gpt_scheme_details(scheme_name, scheme_text, max_tokens=400):
    """Get enriched scheme details from ChatGPT."""
    client = get_openai_client()
    if not client:
        return scheme_text[:1500] if scheme_text else ""
    try:
        prompt = f"""Given this Indian government scheme information, provide a clear summary in 4 short sections: (1) What it is (2) Who is eligible (3) Benefits (4) How to apply. Keep it concise and in plain English.

Scheme name: {scheme_name}

Content:
{ (scheme_text or "")[:2500] }

Format as short paragraphs with section headers."""
        r = client.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.3,
        )
        return (r.choices[0].message.content or "").strip()
    except Exception as e:
        return (scheme_text or "")[:1500] + f"\n\n[Details could not be fetched: {e}]"


def gpt_scheme_search_query(scheme_name, scheme_text, max_tokens=80):
    """Get a 1-2 line Google search query for this scheme (for opening in Google Search)."""
    client = get_openai_client()
    if not client:
        return None
    try:
        prompt = f"""Summarize this Indian government scheme in 1-2 short sentences (max 15-20 words total) that would work as a Google search query to find official information. Output ONLY the search query text, nothing else. No quotes, no labels.

Scheme name: {scheme_name}

Content:
{(scheme_text or "")[:2000]}
"""
        r = client.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.3,
        )
        out = (r.choices[0].message.content or "").strip()
        return out[:200] if out else None
    except Exception:
        return None


def gpt_rectify_scheme(scheme_name, scheme_text, max_tokens=300):
    """Use ChatGPT to rectify/update scheme details before display."""
    client = get_openai_client()
    if not client:
        return scheme_text[:1500] if scheme_text else ""
    try:
        prompt = f"""Review this Indian government scheme text. If there are obvious outdated figures or dates, mention "Check official source for latest updates." Otherwise return a very brief note (2-3 lines) confirming the summary is consistent for display, or suggest one minor correction. If no change needed, say "No updates needed."

Scheme: {scheme_name}

Text:
{(scheme_text or "")[:1800]}
"""
        r = client.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=0.2,
        )
        note = (r.choices[0].message.content or "").strip()
        if "no updates needed" in note.lower() or "no change" in note.lower():
            return scheme_text[:1500] if scheme_text else ""
        return (scheme_text or "")[:1500] + "\n\n---\n" + note
    except Exception:
        return scheme_text[:1500] if scheme_text else ""


# --------------- Routes ---------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/new-schemes")
def new_schemes_page():
    return render_template("new_schemes.html")


@app.route("/about")
def about_page():
    return render_template("about.html")


@app.route("/how-it-works")
def how_it_works_page():
    return render_template("how_it_works.html")


@app.route("/api/predict", methods=["POST", "OPTIONS"])
def api_predict():
    if request.method == "OPTIONS":
        return _cors_response(204)
    try:
        data = request.get_json() or {}
        user = normalize_user(data)
        schemes = predict_schemes(user, top_k=20)
        # Rectify each scheme summary with GPT before sending
        rectified = []
        for s in schemes:
            text = s.get("text", "")
            name = s.get("name", "Scheme")
            display_name = fix_scheme_display_name(name, text)
            rectified_text = gpt_rectify_scheme(display_name, text[:1200])
            link = s.get("link") or extract_link_from_text(text)
            rectified.append({
                "id": s.get("id"),
                "name": display_name,
                "state": s.get("state"),
                "text": rectified_text or text[:1200],
                "eligibility": s.get("eligibility", {}),
                "link": link,
            })
        return jsonify({"schemes": rectified})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/scheme-details", methods=["POST", "OPTIONS"])
def api_scheme_details():
    """Return enriched scheme details + 1-2 line search query for Google (for fixed scrollable panel)."""
    if request.method == "OPTIONS":
        return _cors_response(204)
    try:
        data = request.get_json() or {}
        name = data.get("name", "")
        text = data.get("text", "")
        details = gpt_scheme_details(name, text)
        search_query = gpt_scheme_search_query(name, text)
        return jsonify({"details": details, "search_query": search_query})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/new-schemes", methods=["GET", "POST", "OPTIONS"])
def api_new_schemes():
    """List of Indian government schemes - scraped from Wikipedia."""
    if request.method == "OPTIONS":
        return _cors_response(204)
    try:
        articles, debug = fetch_wikipedia_schemes()
        # Expose as "articles" for template compatibility; include extra fields for UI
        out = {"articles": articles, "source": "wikipedia", "source_url": "https://en.wikipedia.org/wiki/List_of_schemes_of_the_government_of_India"}
        if debug:
            out["debug"] = debug
        return jsonify(out)
    except Exception as e:
        import traceback
        print("[NEW-SCHEMES] API error:", e)
        traceback.print_exc()
        return jsonify({"error": str(e), "articles": [], "debug": {"error": str(e)}}), 200


# Wikipedia schemes list: in-memory cache (list, timestamp)
_wikipedia_schemes_cache = None
_wikipedia_schemes_ts = 0
WIKIPEDIA_CACHE_SEC = 3600  # 1 hour


def fetch_wikipedia_schemes():
    """Scrape list of Indian government schemes from Wikipedia. Returns (list of dicts, debug)."""
    global _wikipedia_schemes_cache, _wikipedia_schemes_ts
    import re
    import time
    debug = {"steps": [], "errors": []}
    url = "https://en.wikipedia.org/wiki/List_of_schemes_of_the_government_of_India"
    if _wikipedia_schemes_cache is not None and (time.time() - _wikipedia_schemes_ts) < WIKIPEDIA_CACHE_SEC:
        debug["steps"].append("Wikipedia: served from cache")
        return _wikipedia_schemes_cache, debug
    try:
        import requests
        from bs4 import BeautifulSoup
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
        r = requests.get(url, headers=headers, timeout=20)
        debug["steps"].append(f"Wikipedia: HTTP {r.status_code}, len={len(r.text)}")
        if not r.ok:
            debug["errors"].append(f"Wikipedia HTTP {r.status_code}")
            return [], debug
        soup = BeautifulSoup(r.text, "html.parser")
        tables = soup.find_all("table", class_="wikitable")
        if not tables:
            debug["errors"].append("Wikipedia: no wikitable found")
            return [], debug
        # First wikitable is the main list (Scheme, CS/CSS, Lead Ministry, Year, Sector, Summary)
        table = tables[0]
        rows = table.find_all("tr")
        schemes = []
        for tr in rows[1:]:  # skip header
            cells = tr.find_all(["td", "th"])
            if len(cells) < 5:
                continue
            # Scheme (col 0): text + first <a href> for link
            scheme_cell = cells[0]
            scheme_links = scheme_cell.find_all("a", href=True)
            scheme_name = (scheme_cell.get_text(separator=" ", strip=True) or "").strip()
            scheme_name = re.sub(r"\s+", " ", scheme_name)
            link = ""
            for a in scheme_links:
                href = (a.get("href") or "").strip()
                if href.startswith("/wiki/") and "cite_note" not in href and "edit" not in href:
                    link = "https://en.wikipedia.org" + href
                    break
                if href.startswith("http"):
                    link = href
                    break
            if not link:
                link = url
            cs_css = (cells[1].get_text(strip=True) or "").strip() if len(cells) > 1 else ""
            ministry = (cells[2].get_text(strip=True) or "").strip() if len(cells) > 2 else ""
            year = (cells[3].get_text(strip=True) or "").strip() if len(cells) > 3 else ""
            sector = (cells[4].get_text(strip=True) or "").strip() if len(cells) > 4 else ""
            summary = (cells[5].get_text(separator=" ", strip=True) or "").strip() if len(cells) > 5 else ""
            summary = re.sub(r"\[\d+\]", "", summary)
            summary = re.sub(r"\s+", " ", summary)[:400]
            if not scheme_name or len(scheme_name) < 2:
                continue
            schemes.append({
                "title": scheme_name,
                "link": link,
                "summary": summary,
                "published": year,
                "year": year,
                "sector": sector,
                "ministry": ministry,
                "type": cs_css,
                "source": "wikipedia",
            })
        _wikipedia_schemes_cache = schemes
        _wikipedia_schemes_ts = time.time()
        debug["steps"].append(f"Wikipedia: parsed {len(schemes)} schemes")
        return schemes, debug
    except Exception as ex:
        debug["errors"].append(f"Wikipedia: {type(ex).__name__}: {ex}")
        import traceback
        traceback.print_exc()
        return [], debug


def _is_scheme_only_title(title):
    """Keep titles that look like scheme announcements; drop news/list articles."""
    if not title or len(title) < 10:
        return False
    t = title.lower()
    # Exclude: list articles, budget roundups, generic news
    exclude = (
        "list of", "full list", "complete list", "budget 20", " - times of india",
        " - cleartax", " - newsbytes", " - jagran", " - adda247", " - airtel",
        " - vajiram", "hack of the day", "check your eligibility",
        "government schemes empower", "list of union government",
        "list of women empowerment", "list of important schemes",
        "skill development schemes and policies",
    )
    if any(x in t for x in exclude):
        return False
    # Prefer: scheme launch, yojana, PIB, announced
    scheme_words = ("scheme", "yojana", "yojna", "launches", "launched", "announced", "pib", "press note", "pm india")
    return any(w in t for w in scheme_words)


def fetch_new_schemes_top20():
    """Fetch top ~20 Indian government scheme announcements only (PIB first, then filtered RSS). Returns (articles, debug_info)."""
    articles = []
    debug = {"steps": [], "errors": []}
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}

    # 1) PIB first (official scheme press releases only)
    debug["steps"].append("Trying PIB (official schemes)...")
    print("[NEW-SCHEMES] Trying PIB first (official schemes only)...")
    if not articles:
        import requests
        from bs4 import BeautifulSoup
        for url in ("https://www.pib.gov.in/NewsPage.aspx", "https://www.pib.gov.in/AllReleasem.aspx"):
            if articles:
                break
            debug["steps"].append(f"Trying PIB: {url.split('/')[-1]}...")
            print(f"[NEW-SCHEMES] Trying PIB: {url}")
            try:
                print(f"[NEW-SCHEMES] Fetching: {url}")
                r = requests.get(url, headers=headers, timeout=15)
                debug["steps"].append(f"PIB: status={r.status_code}, len={len(r.text)}")
                print(f"[NEW-SCHEMES] PIB: status={r.status_code}, response length={len(r.text)}")
                if r.ok:
                    soup = BeautifulSoup(r.text, "html.parser")
                    links = soup.select("a[href*='PressRelease']") or soup.select("a[href*='PressReleasePage']") or soup.select("a[href*='PRID=']")
                    links = links[:20]
                    debug["steps"].append(f"PIB: found {len(links)} press links")
                    print(f"[NEW-SCHEMES] PIB: found {len(links)} press links")
                    for a in links:
                        title = (a.get_text() or "").strip()
                        href = (a.get("href") or "").strip()
                        if title and len(title) > 5 and href:
                            if not href.startswith("http"):
                                href = "https://www.pib.gov.in/" + href.lstrip("/")
                            articles.append({
                                "title": title[:200],
                                "link": href,
                                "summary": "",
                                "published": "",
                            })
                else:
                    debug["errors"].append(f"PIB {url.split('/')[-1]} HTTP {r.status_code}")
                    print(f"[NEW-SCHEMES] PIB returned HTTP {r.status_code}")
            except Exception as ex:
                msg = f"PIB: {type(ex).__name__}: {ex}"
                debug["errors"].append(msg)
                print(f"[NEW-SCHEMES] {msg}")
                import traceback
                traceback.print_exc()

    # 2) Fallback: Google News RSS, filtered to scheme announcements only (no list/news articles)
    if not articles:
        debug["steps"].append("Trying Google News (schemes only filter)...")
        print("[NEW-SCHEMES] Trying Google News with scheme-only filter...")
        try:
            import feedparser
            url = "https://news.google.com/rss/search?q=PM+scheme+launch+India+yojana&hl=en-IN&gl=IN&ceid=IN:en"
            print(f"[NEW-SCHEMES] Fetching: {url}")
            feed = feedparser.parse(url, request_headers=headers)
            n_raw = len(feed.entries) if feed.entries else 0
            for e in (feed.entries or [])[:50]:
                title = (e.get("title") or "").strip()
                if title and _is_scheme_only_title(title):
                    articles.append({
                        "title": title,
                        "link": e.get("link", ""),
                        "summary": (e.get("summary") or "")[:300],
                        "published": e.get("published", ""),
                    })
                    if len(articles) >= 20:
                        break
            debug["steps"].append(f"Google News: {n_raw} raw, {len(articles)} scheme-only")
            print(f"[NEW-SCHEMES] Google News: {n_raw} raw, {len(articles)} scheme-only")
        except Exception as ex:
            msg = f"Google News: {type(ex).__name__}: {ex}"
            debug["errors"].append(msg)
            print(f"[NEW-SCHEMES] {msg}")

    # Live feed only
    if not articles:
        debug["steps"].append("No articles from any source")
        print("[NEW-SCHEMES] No articles from any source. Errors:", debug["errors"])
        articles = [{
            "title": "No live feed available",
            "link": "",
            "summary": "Enable network and refresh the page to load news.",
            "published": "",
        }]
    else:
        print(f"[NEW-SCHEMES] Success: {len(articles)} articles")
    return articles[:20], debug


def _cors_response(status=200):
    r = make_response("", status)
    r.headers["Access-Control-Allow-Origin"] = "*"
    r.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    r.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return r


if __name__ == "__main__":
    app.run(port=5000, debug=True)
