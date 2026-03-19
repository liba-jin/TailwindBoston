import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.metrics import (
    classification_report, ConfusionMatrixDisplay,
    mean_absolute_error, mean_squared_error, r2_score,
)

PLOTS_DIR = "ml/plots"

def evaluate_classifier(clf, X_test, y_test):
    import os; os.makedirs(PLOTS_DIR, exist_ok=True)
    y_pred = clf.predict(X_test)

    print("\n─── Classification Report ───")
    print(classification_report(y_test, y_pred, target_names=['On-Time', 'Delayed']))

    # Confusion matrix
    fig, ax = plt.subplots(figsize=(6, 5))
    ConfusionMatrixDisplay.from_predictions(
        y_test, y_pred,
        display_labels=['On-Time', 'Delayed'],
        cmap='Blues', ax=ax
    )
    ax.set_title("Confusion Matrix — Delay Classification")
    plt.tight_layout()
    plt.savefig(f"{PLOTS_DIR}/confusion_matrix.png", dpi=150)
    plt.close()
    print(f"[Evaluate] Confusion matrix saved → {PLOTS_DIR}/confusion_matrix.png")

    # Feature importance
    _plot_importance(
        clf, list(X_test.columns),
        "Feature Importance — Classifier",
        f"{PLOTS_DIR}/importance_clf.png"
    )


def evaluate_regressor(reg, X_test, y_test):
    import os; os.makedirs(PLOTS_DIR, exist_ok=True)
    y_pred = reg.predict(X_test)

    mae  = mean_absolute_error(y_test, y_pred)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    r2   = r2_score(y_test, y_pred)

    print("\n─── Regression Report (Delayed flights only) ───")
    print(f"  MAE  : {mae:.2f} minutes")
    print(f"  RMSE : {rmse:.2f} minutes")
    print(f"  R²   : {r2:.4f}")

    # Actual vs Predicted scatter
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.scatter(y_test, y_pred, alpha=0.3, s=10, color='steelblue')
    ax.plot([y_test.min(), y_test.max()],
            [y_test.min(), y_test.max()], 'r--', lw=1)
    ax.set_xlabel("Actual Delay (min)")
    ax.set_ylabel("Predicted Delay (min)")
    ax.set_title("Actual vs Predicted Delay")
    plt.tight_layout()
    plt.savefig(f"{PLOTS_DIR}/actual_vs_predicted.png", dpi=150)
    plt.close()
    print(f"[Evaluate] Scatter plot saved → {PLOTS_DIR}/actual_vs_predicted.png")

    # Feature importance
    _plot_importance(
        reg, list(X_test.columns),
        "Feature Importance — Regressor",
        f"{PLOTS_DIR}/importance_reg.png"
    )


def _plot_importance(model, feature_names, title, path):
    imp = pd.Series(model.feature_importances_, index=feature_names)
    imp = imp.sort_values(ascending=True).tail(15)

    fig, ax = plt.subplots(figsize=(8, 6))
    imp.plot(kind='barh', color='steelblue', ax=ax)
    ax.set_title(title)
    ax.set_xlabel("Importance")
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[Evaluate] Feature importance saved → {path}")