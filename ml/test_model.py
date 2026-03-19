"""
Comprehensive model testing for BOS Flight Delay Predictor.
Tests:
  1. K-Fold Cross-Validation
  2. Hyperparameter Tuning (GridSearchCV)
  3. Threshold Analysis (Precision vs Recall tradeoff)

Usage:
    python ml/test_model.py --data data/processed/flight_weather_merged_file.csv
"""
import argparse
import os
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from sklearn.model_selection import (
    train_test_split, KFold, StratifiedKFold,
    GridSearchCV, cross_val_score, cross_validate
)
from sklearn.metrics import (
    classification_report, confusion_matrix, ConfusionMatrixDisplay,
    precision_score, recall_score, f1_score,
    precision_recall_curve, roc_curve, roc_auc_score,
    mean_absolute_error, mean_squared_error, r2_score
)
from preprocess import full_pipeline_train

PLOTS_DIR  = "ml/plots"
MODEL_DIR  = "ml/models"
RESULTS_DIR = "ml/results"

os.makedirs(PLOTS_DIR,   exist_ok=True)
os.makedirs(MODEL_DIR,   exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)


# 1. K-FOLD CROSS VALIDATION
# ═══════════════════════════════════════════════════════════
def run_cross_validation(X, y, n_splits=5):
    print("\n" + "═"*55)
    print(" STEP 1 — K-FOLD CROSS VALIDATION")
    print("═"*55)
    print(f"  Folds : {n_splits}")
    print(f"  Samples: {len(X):,}")

    clf = DecisionTreeClassifier(
        max_depth=8, min_samples_split=50,
        min_samples_leaf=25, class_weight='balanced',
        random_state=42
    )

    skf = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)

    scoring = ['accuracy', 'precision_weighted', 'recall_weighted', 'f1_weighted', 'roc_auc']
    cv_results = cross_validate(clf, X, y, cv=skf, scoring=scoring, return_train_score=True)

    # Print results table
    metrics = {
        'Accuracy':  ('test_accuracy',           'train_accuracy'),
        'Precision': ('test_precision_weighted',  'train_precision_weighted'),
        'Recall':    ('test_recall_weighted',     'train_recall_weighted'),
        'F1 Score':  ('test_f1_weighted',         'train_f1_weighted'),
        'ROC-AUC':   ('test_roc_auc',             'train_roc_auc'),
    }

    print(f"\n  {'Metric':<12} {'Train Mean':>12} {'Train Std':>10} {'Val Mean':>12} {'Val Std':>10}")
    print(f"  {'-'*58}")
    rows = []
    for name, (test_key, train_key) in metrics.items():
        tr_mean = cv_results[train_key].mean()
        tr_std  = cv_results[train_key].std()
        te_mean = cv_results[test_key].mean()
        te_std  = cv_results[test_key].std()
        print(f"  {name:<12} {tr_mean:>12.4f} {tr_std:>10.4f} {te_mean:>12.4f} {te_std:>10.4f}")
        rows.append({'Metric': name, 'Train Mean': round(tr_mean,4),
                     'Train Std': round(tr_std,4), 'Val Mean': round(te_mean,4),
                     'Val Std': round(te_std,4)})

    # Check for overfitting
    f1_gap = cv_results['train_f1_weighted'].mean() - cv_results['test_f1_weighted'].mean()
    print(f"\n  Overfitting gap (F1 train-val): {f1_gap:.4f}", end="")
    if f1_gap > 0.1:
        print("  ⚠️  Possible overfitting")
    else:
        print("  ✅ Acceptable")

    # Plot fold-by-fold F1
    fig, ax = plt.subplots(figsize=(8, 4))
    folds = range(1, n_splits + 1)
    ax.plot(folds, cv_results['train_f1_weighted'], 'o-', label='Train F1', color='steelblue')
    ax.plot(folds, cv_results['test_f1_weighted'],  's-', label='Val F1',   color='coral')
    ax.fill_between(folds,
                    cv_results['test_f1_weighted'] - cv_results['test_f1_weighted'].std(),
                    cv_results['test_f1_weighted'] + cv_results['test_f1_weighted'].std(),
                    alpha=0.15, color='coral')
    ax.set_xlabel("Fold")
    ax.set_ylabel("F1 Score (weighted)")
    ax.set_title(f"{n_splits}-Fold Cross-Validation — F1 Score per Fold")
    ax.legend()
    ax.set_xticks(folds)
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()
    path = f"{PLOTS_DIR}/cv_f1_per_fold.png"
    plt.savefig(path, dpi=150); plt.close()
    print(f"\n  Plot saved → {path}")

    # Save CSV
    pd.DataFrame(rows).to_csv(f"{RESULTS_DIR}/cv_results.csv", index=False)
    print(f"  Results saved → {RESULTS_DIR}/cv_results.csv")

    return cv_results



# 2. HYPERPARAMETER TUNING — GridSearchCV
# ═══════════════════════════════════════════════════════════
def run_hyperparameter_tuning(X_train, y_train, X_test, y_test):
    print("\n" + "═"*55)
    print(" STEP 2 — HYPERPARAMETER TUNING (GridSearchCV)")
    print("═"*55)

    param_grid = {
        'max_depth':        [4, 6, 8, 10, None],
        'min_samples_split': [20, 50, 100],
        'min_samples_leaf':  [10, 25, 50],
        'criterion':         ['gini', 'entropy'],
    }

    total_combos = (
        len(param_grid['max_depth']) *
        len(param_grid['min_samples_split']) *
        len(param_grid['min_samples_leaf']) *
        len(param_grid['criterion'])
    )
    print(f"  Searching {total_combos} combinations × 3 folds = {total_combos*3} fits...")

    skf = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)
    grid = GridSearchCV(
        DecisionTreeClassifier(class_weight='balanced', random_state=42),
        param_grid,
        cv=skf,
        scoring='f1_weighted',
        n_jobs=-1,
        verbose=1,
        return_train_score=True,
    )
    grid.fit(X_train, y_train)

    print(f"\n  Best params : {grid.best_params_}")
    print(f"  Best CV F1  : {grid.best_score_:.4f}")

    # Evaluate best model on test set
    best_clf = grid.best_estimator_
    y_pred   = best_clf.predict(X_test)
    print("\n  ── Test Set Performance (best model) ──")
    print(classification_report(y_test, y_pred, target_names=['On-Time', 'Delayed']))

    # Compare default vs best
    default_clf = DecisionTreeClassifier(
        max_depth=8, min_samples_split=50, min_samples_leaf=25,
        class_weight='balanced', random_state=42
    )
    default_clf.fit(X_train, y_train)
    y_pred_default = default_clf.predict(X_test)

    comp = pd.DataFrame({
        'Metric': ['Accuracy', 'Precision', 'Recall', 'F1'],
        'Default': [
            round(float((y_pred_default == y_test).mean()), 4),
            round(float(precision_score(y_test, y_pred_default, average='weighted')), 4),
            round(float(recall_score(y_test, y_pred_default, average='weighted')), 4),
            round(float(f1_score(y_test, y_pred_default, average='weighted')), 4),
        ],
        'Tuned': [
            round(float((y_pred == y_test).mean()), 4),
            round(float(precision_score(y_test, y_pred, average='weighted')), 4),
            round(float(recall_score(y_test, y_pred, average='weighted')), 4),
            round(float(f1_score(y_test, y_pred, average='weighted')), 4),
        ],
    })
    comp['Improvement'] = (comp['Tuned'] - comp['Default']).round(4)
    print("\n  ── Default vs Tuned ──")
    print(comp.to_string(index=False))

    # Bar chart comparison
    x   = np.arange(len(comp))
    w   = 0.35
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(x - w/2, comp['Default'], w, label='Default',  color='steelblue')
    ax.bar(x + w/2, comp['Tuned'],   w, label='Tuned',    color='coral')
    ax.set_xticks(x); ax.set_xticklabels(comp['Metric'])
    ax.set_ylabel('Score'); ax.set_ylim(0, 1.1)
    ax.set_title('Default vs Tuned Classifier')
    ax.legend(); ax.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()
    path = f"{PLOTS_DIR}/default_vs_tuned.png"
    plt.savefig(path, dpi=150); plt.close()
    print(f"\n  Plot saved → {path}")

    # Save best params
    comp.to_csv(f"{RESULTS_DIR}/tuning_comparison.csv", index=False)
    pd.DataFrame([grid.best_params_]).to_csv(f"{RESULTS_DIR}/best_params.csv", index=False)
    print(f"  Results saved → {RESULTS_DIR}/tuning_comparison.csv")

    # Save best model
    path_pkl = f"{MODEL_DIR}/classifier.pkl"
    joblib.dump(best_clf, path_pkl)
    print(f"  Best model saved → {path_pkl}")

    return best_clf, grid



# 3. THRESHOLD ANALYSIS — Precision vs Recall tradeoff
# ═══════════════════════════════════════════════════════════
def run_threshold_analysis(clf, X_test, y_test):
    print("\n" + "═"*55)
    print(" STEP 3 — THRESHOLD ANALYSIS")
    print("═"*55)

    y_proba = clf.predict_proba(X_test)[:, 1]  # probability of "Delayed"

    # Precision-Recall curve
    precision, recall, pr_thresholds = precision_recall_curve(y_test, y_proba)
    f1_scores = np.where(
        (precision + recall) == 0, 0,
        2 * precision * recall / (precision + recall)
    )

    # ROC curve
    fpr, tpr, roc_thresholds = roc_curve(y_test, y_proba)
    auc = roc_auc_score(y_test, y_proba)
    print(f"  ROC-AUC Score: {auc:.4f}")

    # Best threshold by F1
    best_idx       = np.argmax(f1_scores[:-1])
    best_threshold = pr_thresholds[best_idx]
    best_f1        = f1_scores[best_idx]
    best_precision = precision[best_idx]
    best_recall    = recall[best_idx]

    print(f"\n  Default threshold (0.50):")
    y_pred_default = (y_proba >= 0.50).astype(int)
    print(f"    Precision : {precision_score(y_test, y_pred_default):.4f}")
    print(f"    Recall    : {recall_score(y_test, y_pred_default):.4f}")
    print(f"    F1        : {f1_score(y_test, y_pred_default):.4f}")

    print(f"\n  Best threshold ({best_threshold:.2f}) — maximises F1:")
    y_pred_best = (y_proba >= best_threshold).astype(int)
    print(f"    Precision : {best_precision:.4f}")
    print(f"    Recall    : {best_recall:.4f}")
    print(f"    F1        : {best_f1:.4f}")

    # Threshold sweep table (every 0.05)
    rows = []
    for t in np.arange(0.20, 0.85, 0.05):
        yp = (y_proba >= t).astype(int)
        rows.append({
            'Threshold': round(float(t), 2),
            'Precision': round(float(precision_score(y_test, yp, zero_division=0)), 4),
            'Recall':    round(float(recall_score(y_test, yp, zero_division=0)), 4),
            'F1':        round(float(f1_score(y_test, yp, zero_division=0)), 4),
        })
    sweep_df = pd.DataFrame(rows)
    print(f"\n  Threshold Sweep:\n{sweep_df.to_string(index=False)}")
    sweep_df.to_csv(f"{RESULTS_DIR}/threshold_sweep.csv", index=False)

    # ── Plots ──
    fig = plt.figure(figsize=(14, 5))
    gs  = gridspec.GridSpec(1, 3, figure=fig, wspace=0.35)

    # Plot 1: Precision-Recall curve
    ax1 = fig.add_subplot(gs[0])
    ax1.plot(recall, precision, color='steelblue', lw=1.5)
    ax1.scatter(best_recall, best_precision, color='red', zorder=5,
                label=f'Best threshold = {best_threshold:.2f}')
    ax1.set_xlabel('Recall');  ax1.set_ylabel('Precision')
    ax1.set_title('Precision-Recall Curve')
    ax1.legend(fontsize=9);    ax1.grid(linestyle='--', alpha=0.5)

    # Plot 2: ROC curve
    ax2 = fig.add_subplot(gs[1])
    ax2.plot(fpr, tpr, color='coral', lw=1.5, label=f'AUC = {auc:.3f}')
    ax2.plot([0,1],[0,1], 'k--', lw=0.8)
    ax2.set_xlabel('False Positive Rate')
    ax2.set_ylabel('True Positive Rate')
    ax2.set_title('ROC Curve')
    ax2.legend(fontsize=9);    ax2.grid(linestyle='--', alpha=0.5)

    # Plot 3: Threshold sweep — Precision/Recall/F1 vs threshold
    ax3 = fig.add_subplot(gs[2])
    ax3.plot(sweep_df['Threshold'], sweep_df['Precision'], 'o-', label='Precision', color='steelblue')
    ax3.plot(sweep_df['Threshold'], sweep_df['Recall'],    's-', label='Recall',    color='coral')
    ax3.plot(sweep_df['Threshold'], sweep_df['F1'],        '^-', label='F1',        color='green')
    ax3.axvline(best_threshold, color='red', linestyle='--', lw=1,
                label=f'Best = {best_threshold:.2f}')
    ax3.set_xlabel('Threshold'); ax3.set_ylabel('Score')
    ax3.set_title('Metrics vs Threshold')
    ax3.legend(fontsize=9);      ax3.grid(linestyle='--', alpha=0.5)

    plt.suptitle('Threshold Analysis — BOS Delay Classifier', fontsize=13, y=1.02)
    plt.tight_layout()
    path = f"{PLOTS_DIR}/threshold_analysis.png"
    plt.savefig(path, dpi=150, bbox_inches='tight'); plt.close()
    print(f"\n  Plot saved → {path}")
    print(f"  Results saved → {RESULTS_DIR}/threshold_sweep.csv")

    return best_threshold



# MAIN
# ═══════════════════════════════════════════════════════════
def main(data_path: str):
    # Load + preprocess using full pipeline
    X, y_clf, X_reg, y_reg, artifacts = full_pipeline_train(data_path)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y_clf, test_size=0.2, random_state=42, stratify=y_clf
    )

    # ── Step 1: Cross-Validation ──
    run_cross_validation(X, y_clf, n_splits=5)

    # ── Step 2: Hyperparameter Tuning ──
    best_clf, grid = run_hyperparameter_tuning(X_train, y_train, X_test, y_test)

    # ── Step 3: Threshold Analysis ──
    best_threshold = run_threshold_analysis(best_clf, X_test, y_test)

    # ── Summary ──
    print("\n" + "═"*55)
    print(" TESTING COMPLETE — Summary")
    print("═"*55)
    print(f"  Best hyperparams  : {grid.best_params_}")
    print(f"  Best CV F1        : {grid.best_score_:.4f}")
    print(f"  Best threshold    : {best_threshold:.2f}")
    print(f"\n  Saved files:")
    print(f"    ml/models/classifier.pkl     ← retrained best model")
    print(f"    ml/plots/cv_f1_per_fold.png")
    print(f"    ml/plots/default_vs_tuned.png")
    print(f"    ml/plots/threshold_analysis.png")
    print(f"    ml/results/cv_results.csv")
    print(f"    ml/results/tuning_comparison.csv")
    print(f"    ml/results/best_params.csv")
    print(f"    ml/results/threshold_sweep.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--data",
        default="data/processed/merged_file.csv",
        help="Path to merged flight+weather CSV"
    )
    args = parser.parse_args()
    main(args.data)