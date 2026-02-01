"""Config for model training - paths and constants."""
import os

# Paths relative to project root
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATASET_DIR = os.path.join(PROJECT_ROOT, "dataset")
OUTPUT_DIR = os.path.join(PROJECT_ROOT, "model_output")
MODEL_PATH = os.path.join(OUTPUT_DIR, "scheme_model.pkl")
METADATA_PATH = os.path.join(OUTPUT_DIR, "schemes_metadata.json")
VECTORIZER_PATH = os.path.join(OUTPUT_DIR, "tfidf_vectorizer.pkl")

# Eligibility keywords for extraction from scheme text (case-insensitive)
ELIGIBILITY_KEYWORDS = {
    "categories": {
        "farmer": ["farmer", "agriculture", "kisan", "crop", "fasal", "bima", "pmfby", "farming", "rythu", "annadata", "agri", "cultivation", "harvest", "krishi"],
        "women": ["women", "female", "lady", "mahila", "beti", "ujjwala", "lpg"],
        "student": ["student", "education", "scholarship", "shiksha", "abhiyan", "rusa"],
        "bpl": ["bpl", "below poverty", "poor", "sec", "socio economic"],
        "sc_st": ["sc", "st", "obc", "caste", "reserved", "dalit"],
        "senior_citizen": ["senior citizen", "pension", "old age", "60 years", "elderly"],
        "unorganized": ["unorganized", "worker", "labour", "labourer", "construction"],
        "general": ["all", "resident", "citizen", "household"],
    },
    "area": {
        "rural": ["rural", "village", "gram", "panchayat", "farm"],
        "urban": ["urban", "city", "municipal", "town"],
        "both": ["rural", "urban", "all india", "nationwide"],
    },
    "gender": {
        "male": ["male", "men", "farmer"],  # farmer often implies any
        "female": ["women", "female", "woman", "lady", "mahila", "beti", "mother"],
        "any": ["all", "any", "family", "household", "citizen"],
    },
}

# Indian states/UTs mapping (folder name -> display name)
STATE_FOLDERS = [
    "andhra-pradesh", "assam", "bihar", "central", "chandigarh", "chhattisgarh",
    "delhi", "goa", "gujarat", "haryana", "himachal-pradesh", "jammu-kashmir",
    "jharkhand", "karnataka", "kerala", "madhya-pradesh", "maharashtra", "manipur",
    "meghalaya", "mizoram", "odisha", "punjab", "rajasthan", "tamilnadu",
    "telangana", "tripura", "uttar-pradesh", "uttarakhand", "west-bengal",
]

# For central schemes, applicable to all states
CENTRAL_STATE = "central"
