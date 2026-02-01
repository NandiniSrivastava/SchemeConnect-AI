"""Build eligibility metadata for each scheme from text using keywords."""
import re
try:
    from .config import ELIGIBILITY_KEYWORDS
except ImportError:
    from config import ELIGIBILITY_KEYWORDS

# Regex to find scheme/official links (full URL or gov.in/nic.in domain)
URL_PATTERN = re.compile(
    r"https?://[^\s\)\]\"'\s<>]+|"
    r"(?:official\s+website|portal|visit|at|apply\s+at)\s*[:\s]*([a-z0-9][a-z0-9.-]*\.(?:gov|nic)\.in[a-z0-9/.-]*)",
    re.IGNORECASE
)
GOV_DOMAIN = re.compile(r"\.(gov|nic)\.in", re.IGNORECASE)


def extract_link(text):
    """
    Extract first scheme/official link from text. Prefers gov.in / nic.in URLs.
    Returns None if no link found.
    """
    if not text:
        return None
    # Prefer lines with "reference link", "official", "Content Source"
    lines = text.split("\n")
    for line in lines:
        lower = line.lower()
        if "reference link" in lower or "content source" in lower or "official website" in lower or "official portal" in lower:
            urls = re.findall(r"https?://[^\s\)\]\"'\s<>]+", line)
            if urls:
                for u in urls:
                    if GOV_DOMAIN.search(u):
                        return u.strip().rstrip(".,;")
                return urls[0].strip().rstrip(".,;")
            # Bare domain e.g. wbhousing.gov.in
            m = re.search(r"([a-z0-9][a-z0-9.-]*\.(?:gov|nic)\.in[a-z0-9/.-]*)", line, re.IGNORECASE)
            if m:
                return "https://" + m.group(1).strip().rstrip(".,;")
    # Fallback: first https URL in whole text
    urls = re.findall(r"https?://[^\s\)\]\"'\s<>]+", text)
    for u in urls:
        if GOV_DOMAIN.search(u):
            return u.strip().rstrip(".,;")
    if urls:
        return urls[0].strip().rstrip(".,;")
    # Bare gov.in domain anywhere
    m = re.search(r"([a-z0-9][a-z0-9.-]*\.(?:gov|nic)\.in[a-z0-9/.-]*)", text, re.IGNORECASE)
    if m:
        return "https://" + m.group(1).strip().rstrip(".,;")
    return None


def extract_eligibility(text):
    """
    Extract eligibility hints from scheme text (keyword-based).
    Returns dict: categories[], area, gender[], age_min, age_max, income_max (None if not found).
    """
    t = (text or "").lower()
    categories = []
    for cat, keywords in ELIGIBILITY_KEYWORDS["categories"].items():
        if any(kw in t for kw in keywords):
            categories.append(cat)
    if not categories:
        categories = ["general"]

    area = "both"
    for ar, keywords in ELIGIBILITY_KEYWORDS["area"].items():
        if ar == "both":
            continue
        if any(kw in t for kw in keywords):
            area = ar
            break

    gender = []
    for g, keywords in ELIGIBILITY_KEYWORDS["gender"].items():
        if any(kw in t for kw in keywords):
            gender.append(g)
    if not gender:
        gender = ["any"]

    # Simple age extraction (e.g. "18 to 60 years", "age of 60")
    age_min, age_max = None, None
    age_pat = re.findall(r"(\d+)\s*to\s*(\d+)\s*years?", t)
    if age_pat:
        age_min = int(age_pat[0][0])
        age_max = int(age_pat[0][1])
    else:
        for m in re.finditer(r"age\s*(?:of|group)?\s*(\d+)", t):
            val = int(m.group(1))
            if val >= 50:
                age_max = val if age_max is None else max(age_max, val)
            else:
                age_min = val if age_min is None else min(age_min, val) if age_min else val

    # Income (e.g. "Rs. 5 lakh", "income 2 lakh")
    income_max = None
    for m in re.finditer(r"(?:income|salary|earn|below).*?(\d+)\s*(?:lakh|lac)", t):
        income_max = int(m.group(1))
        break
    if income_max is None:
        for m in re.findall(r"rs\.?\s*(\d+)\s*lakh", t):
            income_max = int(m)
            break

    return {
        "categories": list(set(categories)),
        "area": area,
        "gender": list(set(gender)),
        "age_min": age_min,
        "age_max": age_max,
        "income_max_lakh": income_max,
    }


def build_schemes_metadata(schemes_list):
    """Add eligibility and link to each scheme dict."""
    for s in schemes_list:
        s["eligibility"] = extract_eligibility(s.get("text", ""))
        s["link"] = extract_link(s.get("text", ""))
    return schemes_list
