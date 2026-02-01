"""Load scheme documents from dataset folder."""
import os
import re
try:
    from .config import DATASET_DIR, STATE_FOLDERS
except ImportError:
    from config import DATASET_DIR, STATE_FOLDERS

# Boilerplate lines to skip when extracting scheme name
BOILERPLATE_PATTERNS = (
    "table of contents",
    "content source",
    "save as pdf",
    "read the complete",
    "(adsbygoogle",
    "apply online",
    "click here",
    "homepage",
)


def get_scheme_name_from_text(text, state_slug, filename):
    """Extract scheme name from first meaningful line or filename."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    for line in lines[:15]:
        # Skip ads, short lines
        if len(line) < 10 or re.search(r"\(adsbygoogle", line):
            continue
        lower = line.lower()
        if any(bp in lower for bp in BOILERPLATE_PATTERNS):
            continue
        # Skip lines that are only "Table of Contents" style
        if lower.strip() == "table of contents":
            continue
        # Prefer lines that look like titles (no full URL, not gov.in link)
        if not line.startswith("http") and "gov.in" not in line[:50]:
            clean = re.sub(r"\s+", " ", line)[:200]
            if clean:
                return clean
    # Fallback: state + doc id
    doc_id = os.path.splitext(os.path.basename(filename))[0]
    return f"Scheme ({state_slug} - {doc_id})"


def load_all_schemes(max_schemes=None):
    """
    Load all .txt files from dataset/.
    Returns list of dicts: {id, state, state_slug, name, text, filepath}.
    If max_schemes is set, stop after that many (for quick tests).
    """
    schemes = []
    scheme_id = 0
    for state_slug in STATE_FOLDERS:
        if max_schemes and len(schemes) >= max_schemes:
            break
        state_dir = os.path.join(DATASET_DIR, state_slug)
        if not os.path.isdir(state_dir):
            continue
        for fname in sorted(os.listdir(state_dir)):
            if not fname.endswith(".txt"):
                continue
            filepath = os.path.join(state_dir, fname)
            try:
                with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            except Exception:
                continue
            name = get_scheme_name_from_text(text, state_slug, fname)
            scheme_id += 1
            schemes.append({
                "id": str(scheme_id),
                "state": state_slug.replace("-", " ").title(),
                "state_slug": state_slug,
                "name": name,
                "text": text[:8000],  # cap for model/metadata
                "filepath": filepath,
            })
    return schemes
