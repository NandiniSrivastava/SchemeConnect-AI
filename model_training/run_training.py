"""
Run full training pipeline: load dataset -> build metadata -> train -> save -> evaluate.
Run from project root: python -m model_training.run_training
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model_training.load_dataset import load_all_schemes
from model_training.train_model import train, predict, evaluate_accuracy
from model_training.config import MODEL_PATH, METADATA_PATH, OUTPUT_DIR


def main():
    import os
    max_schemes = os.environ.get("MAX_SCHEMES")  # e.g. MAX_SCHEMES=500 for quick test
    max_schemes = int(max_schemes) if max_schemes else None
    print("Loading dataset...")
    schemes = load_all_schemes(max_schemes=max_schemes)
    print(f"Loaded {len(schemes)} schemes.")

    print("Training model (metadata + TF-IDF)...")
    model_data, schemes_with_meta = train(schemes, save=True)
    print(f"Saved model to {MODEL_PATH}, metadata to {METADATA_PATH}.")

    print("Evaluating (coverage on random user profiles)...")
    acc = evaluate_accuracy(model_data, schemes_with_meta, sample_size=min(50, len(schemes)))
    print(f"Coverage accuracy (non-empty results): {acc:.2%}")

    # Quick sanity predict
    test_user = {"state": "gujarat", "category": "farmer", "urban_rural": "rural", "sex": "any", "age": 30, "annual_salary": 200000}
    pred = predict(model_data, test_user, top_k=5)
    print(f"Sample prediction for Gujarat farmer: {len(pred)} schemes.")
    for p in pred[:2]:
        print(f"  - {p['name'][:60]}...")
    print("Done.")


if __name__ == "__main__":
    main()
