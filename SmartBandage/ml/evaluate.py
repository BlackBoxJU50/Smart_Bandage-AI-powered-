"""
Smart Bandage - ML Model Evaluation
Standalone script to evaluate trained model performance with metrics & visualizations.
Run: python evaluate.py
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, ConfusionMatrixDisplay, classification_report,
    roc_curve, auc, roc_auc_score
)
import json
import os

# ============================================================
# Configuration
# ============================================================
DATASET_PATH = 'wound_dataset.csv'
RESULTS_DIR = 'evaluation_results'
os.makedirs(RESULTS_DIR, exist_ok=True)

print("=" * 60)
print("SMART BANDAGE - ML MODEL EVALUATION")
print("=" * 60)

# ============================================================
# 1. Load Dataset
# ============================================================
print("\n[1] Loading Dataset...")
df = pd.read_csv(DATASET_PATH)
print(f"    Samples: {df.shape[0]}, Features: {df.shape[1]}")
print(f"    Columns: {list(df.columns)}")

# ============================================================
# 2. Preprocessing
# ============================================================
print("\n[2] Preprocessing Data...")
df['Infected'] = df['Infected'].map({'Negative': 0, 'Positive': 1})

X = df[['Temperature', 'Moisture', 'pH']].values
y = df['Infected'].values

print(f"    Class distribution: Negative={sum(y==0)}, Positive={sum(y==1)}")

# ============================================================
# 3. Split & Scale
# ============================================================
print("\n[3] Train/Test Split (80/20)...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"    Train: {X_train.shape[0]}, Test: {X_test.shape[0]}")

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ============================================================
# 4. Train Logistic Regression (best for ESP32)
# ============================================================
print("\n[4] Training Logistic Regression...")
model = LogisticRegression(random_state=42)
model.fit(X_train_scaled, y_train)

# ============================================================
# 5. Predictions
# ============================================================
y_pred = model.predict(X_test_scaled)
y_prob = model.predict_proba(X_test_scaled)[:, 1]

# ============================================================
# 6. Metrics Calculation
# ============================================================
print("\n[5] Evaluation Metrics:")
print("-" * 60)

acc = accuracy_score(y_test, y_pred)
prec = precision_score(y_test, y_pred, zero_division=0)
rec = recall_score(y_test, y_pred, zero_division=0)
f1 = f1_score(y_test, y_pred, zero_division=0)
cm = confusion_matrix(y_test, y_pred)
roc_auc = roc_auc_score(y_test, y_prob)

print(f"    Accuracy:       {acc:.4f}")
print(f"    Precision:      {prec:.4f}")
print(f"    Recall:          {rec:.4f}")
print(f"    F1 Score:        {f1:.4f}")
print(f"    ROC-AUC:         {roc_auc:.4f}")
print(f"    Confusion Matrix:")
print(f"      TN={cm[0][0]}  FP={cm[0][1]}")
print(f"      FN={cm[1][0]}  TP={cm[1][1]}")

print("\n" + classification_report(y_test, y_pred, target_names=['Negative', 'Positive']))

# ============================================================
# 7. Save Metrics to JSON
# ============================================================
metrics = {
    'model': 'Logistic Regression',
    'accuracy': acc,
    'precision': prec,
    'recall': rec,
    'f1_score': f1,
    'roc_auc': roc_auc,
    'confusion_matrix': {
        'true_negative': int(cm[0][0]),
        'false_positive': int(cm[0][1]),
        'false_negative': int(cm[1][0]),
        'true_positive': int(cm[1][1])
    },
    'test_samples': len(y_test),
    'training_samples': len(y_train)
}

metrics_path = os.path.join(RESULTS_DIR, 'metrics.json')
with open(metrics_path, 'w') as f:
    json.dump(metrics, f, indent=2)
print(f"\n    Metrics saved to: {metrics_path}")

# ============================================================
# 8. Visualizations
# ============================================================
print("\n[6] Generating Visualizations...")

# 8a. Confusion Matrix
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=['Negative', 'Positive'])
disp.plot(ax=axes[0], cmap='Blues', values_format='d')
axes[0].set_title('Confusion Matrix - Logistic Regression')

# 8b. ROC Curve
fpr, tpr, _ = roc_curve(y_test, y_prob)
axes[1].plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.4f})')
axes[1].plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random Classifier')
axes[1].set_xlim([0.0, 1.0])
axes[1].set_ylim([0.0, 1.05])
axes[1].set_xlabel('False Positive Rate')
axes[1].set_ylabel('True Positive Rate')
axes[1].set_title('ROC Curve - Logistic Regression')
axes[1].legend(loc='lower right')
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
viz_path = os.path.join(RESULTS_DIR, 'evaluation_plots.png')
plt.savefig(viz_path, dpi=150)
print(f"    Evaluation plots saved to: {viz_path}")
plt.close()

# 8c. Feature Importance Plot
plt.figure(figsize=(8, 5))
features = ['Temperature', 'Moisture', 'pH']
coeffs = model.coef_[0]
colors = ['coral' if c > 0 else 'steelblue' for c in coeffs]
plt.bar(features, coeffs, color=colors)
plt.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
plt.title('Logistic Regression Coefficients (Feature Importance)')
plt.ylabel('Coefficient Value')
plt.grid(True, alpha=0.3, axis='y')
coeff_path = os.path.join(RESULTS_DIR, 'feature_importance.png')
plt.savefig(coeff_path, dpi=150)
print(f"    Feature importance plot saved to: {coeff_path}")
plt.close()

# ============================================================
# 9. Summary
# ============================================================
print("\n" + "=" * 60)
print("EVALUATION COMPLETE")
print("=" * 60)
print(f"  Best Model: Logistic Regression")
print(f"  Accuracy:   {acc:.4f} ({acc*100:.1f}%)")
print(f"  ROC-AUC:    {roc_auc:.4f}")
print(f"  Precision:  {prec:.4f}")
print(f"  Recall:     {rec:.4f}")
print(f"  F1 Score:   {f1:.4f}")
print(f"\n  Outputs saved to: {RESULTS_DIR}/")
print("=" * 60)

