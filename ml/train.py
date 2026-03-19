"""
Train Decision Tree classifier + regressor for BOS flight delay prediction.
Usage:
    python ml/train.py --data data/processed/merged_file.csv
"""
import argparse
import joblib
import os
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.model_selection import train_test_split
from preprocess import full_pipeline_train
from evaluate import evaluate_classifier, evaluate_regressor

MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")

def train(data_path: str):
    os.makedirs(MODEL_DIR, exist_ok=True)

    # ── Full pipeline ──
    X, y_clf, X_reg, y_reg, artifacts = full_pipeline_train(data_path)
    rates    = artifacts['rates']
    encoders = artifacts['encoders']

    # ── Classification ──
    Xc_tr, Xc_te, yc_tr, yc_te = train_test_split(
        X, y_clf, test_size=0.2, random_state=42, stratify=y_clf
    )
    print("\n[Train] Training DecisionTreeClassifier...")
    clf = DecisionTreeClassifier(
        max_depth=8, min_samples_split=50,
        min_samples_leaf=25, class_weight='balanced',
        random_state=42,
    )
    clf.fit(Xc_tr, yc_tr)
    evaluate_classifier(clf, Xc_te, yc_te)

    # ── Regression ──
    Xr_tr, Xr_te, yr_tr, yr_te = train_test_split(
        X_reg, y_reg, test_size=0.2, random_state=42
    )
    print("\n[Train] Training DecisionTreeRegressor...")
    reg = DecisionTreeRegressor(
        max_depth=8, min_samples_split=50,
        min_samples_leaf=25, random_state=42,
    )
    reg.fit(Xr_tr, yr_tr)
    evaluate_regressor(reg, Xr_te, yr_te)

    # ── Save everything ──
    joblib.dump(clf,      os.path.join(MODEL_DIR, "classifier.pkl"))
    joblib.dump(reg,      os.path.join(MODEL_DIR, "regressor.pkl"))
    joblib.dump(rates,    os.path.join(MODEL_DIR, "rates.pkl"))
    joblib.dump(encoders, os.path.join(MODEL_DIR, "encoders.pkl"))

    print(f"\n[Train] All files saved to {MODEL_DIR}/")
    print("  classifier.pkl")
    print("  regressor.pkl")
    print("  rates.pkl       ← historical delay rates")
    print("  encoders.pkl    ← fitted label encoders")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data/processed/merged_file.csv")
    args = parser.parse_args()
    train(args.data)