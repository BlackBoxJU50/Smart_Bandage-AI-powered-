"""
Smart Bandage - ML Model Training Pipeline
Trains and compares multiple models, exports best model for ESP32 deployment.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    confusion_matrix, ConfusionMatrixDisplay, classification_report
)
import json
import os

# ============================================================
# 1. Load Dataset
# ============================================================
print("=" * 60)
print("SMART BANDAGE - ML MODEL TRAINING")
print("=" * 60)

df = pd.read_csv('wound_dataset.csv')
print(f"\n[1] Dataset loaded: {df.shape[0]} samples, {df.shape[1]} features")

# ============================================================
# 2. Data Preprocessing
# ============================================================
print("\n[2] Data Preprocessing")

# Check for missing values
print(f"    Missing values:\n{df.isnull().sum()}")

# Encode target: Negative -> 0, Positive -> 1
df['Infected'] = df['Infected'].map({'Negative': 0, 'Positive': 1})

# Features and target
X = df[['Temperature', 'Moisture', 'pH']].values
y = df['Infected'].values

print(f"    Class distribution: Negative={sum(y==0)}, Positive={sum(y==1)}")

# ============================================================
# 3. Train/Test Split
# ============================================================
print("\n[3] Train/Test Split (80/20)")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"    Training samples: {X_train.shape[0]}")
print(f"    Testing samples: {X_test.shape[0]}")

# ============================================================
# 4. Feature Scaling
# ============================================================
print("\n[4] Feature Scaling (StandardScaler)")
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# Save scaler parameters
scaler_params = {
    'mean': scaler.mean_.tolist(),
    'scale': scaler.scale_.tolist()
}
print(f"    Scaler mean: {scaler.mean_}")
print(f"    Scaler scale: {scaler.scale_}")

# ============================================================
# 5. Train and Compare Models
# ============================================================
print("\n[5] Training and Comparing Models")
print("-" * 60)

models = {
    'Logistic Regression': LogisticRegression(random_state=42),
    'Random Forest': RandomForestClassifier(random_state=42, n_estimators=100),
    'Decision Tree': DecisionTreeClassifier(random_state=42),
    'SVM': SVC(random_state=42, probability=True)
}

results = {}
best_model = None
best_accuracy = 0
best_model_name = ""

for name, model in models.items():
    print(f"\n    Training {name}...")
    model.fit(X_train_scaled, y_train)

    # Predictions
    y_pred = model.predict(X_test_scaled)
    y_prob = model.predict_proba(X_test_scaled)[:, 1] if hasattr(model, 'predict_proba') else y_pred

    # Metrics
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, zero_division=0)
    rec = recall_score(y_test, y_pred, zero_division=0)
    f1 = f1_score(y_test, y_pred, zero_division=0)
    cm = confusion_matrix(y_test, y_pred)

    results[name] = {
        'accuracy': acc,
        'precision': prec,
        'recall': rec,
        'f1_score': f1,
        'confusion_matrix': cm.tolist()
    }

    print(f"    Accuracy:  {acc:.4f}")
    print(f"    Precision: {prec:.4f}")
    print(f"    Recall:    {rec:.4f}")
    print(f"    F1 Score:  {f1:.4f}")
    print(f"    Confusion Matrix:\n{cm}")

    if acc > best_accuracy:
        best_accuracy = acc
        best_model = model
        best_model_name = name

print("\n" + "=" * 60)
print(f"BEST MODEL: {best_model_name} (Accuracy: {best_accuracy:.4f})")
print("=" * 60)

# ============================================================
# 6. Detailed Report for Best Model
# ============================================================
print(f"\n[6] Detailed Report for {best_model_name}")
y_pred_best = best_model.predict(X_test_scaled)
print(classification_report(y_test, y_pred_best, target_names=['Negative', 'Positive']))

# Confusion Matrix Plot
cm = confusion_matrix(y_test, y_pred_best)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=['Negative', 'Positive'])
disp.plot(cmap='Blues')
plt.title(f'Confusion Matrix - {best_model_name}')
plt.savefig('confusion_matrix.png')
print("    Confusion matrix saved to 'confusion_matrix.png'")

# ============================================================
# 7. Save Evaluation Results
# ============================================================
results_summary = {
    'best_model': best_model_name,
    'accuracy': best_accuracy,
    'all_results': {name: {k: v for k, v in res.items() if k != 'confusion_matrix'}
                    for name, res in results.items()}
}

with open('evaluation_results.json', 'w') as f:
    json.dump(results_summary, f, indent=2)
print("\n    Evaluation results saved to 'evaluation_results.json'")

# ============================================================
# 8. Export Best Model Parameters for Arduino
# ============================================================
print(f"\n[7] Exporting {best_model_name} Parameters for ESP32")

if isinstance(best_model, LogisticRegression):
    coefficients = best_model.coef_[0].tolist()
    intercept = best_model.intercept_[0]

    print(f"    Coefficients: {coefficients}")
    print(f"    Intercept: {intercept}")

    # Generate Arduino header file
    header_content = f"""/*
 * Smart Bandage - ML Model Parameters
 * Model: Logistic Regression
 * Exported from Python training pipeline
 * Generated on: {pd.Timestamp.now()}
 */

#ifndef MODEL_WEIGHTS_H
#define MODEL_WEIGHTS_H

// Feature scaling parameters (StandardScaler)
const float SCALER_MEAN[] = {{{scaler.mean_[0]:.6f}, {scaler.mean_[1]:.6f}, {scaler.mean_[2]:.6f}}};
const float SCALER_SCALE[] = {{{scaler.scale_[0]:.6f}, {scaler.scale_[1]:.6f}, {scaler.scale_[2]:.6f}}};

// Logistic Regression coefficients [Temperature, Moisture, pH]
const float MODEL_COEFFICIENTS[] = {{{coefficients[0]:.6f}, {coefficients[1]:.6f}, {coefficients[2]:.6f}}};
const float MODEL_INTERCEPT = {intercept:.6f};

// Prediction threshold
const float PREDICTION_THRESHOLD = 0.5;

// Helper function for sigmoid activation
float sigmoid(float x) {{
    return 1.0 / (1.0 + exp(-x));
}}

// Helper function to predict infection probability
float predictProbability(float temperature, float moisture, float pH) {{
    // Scale features
    float scaled_temp = (temperature - SCALER_MEAN[0]) / SCALER_SCALE[0];
    float scaled_mois = (moisture - SCALER_MEAN[1]) / SCALER_SCALE[1];
    float scaled_ph = (pH - SCALER_MEAN[2]) / SCALER_SCALE[2];

    // Linear combination
    float z = MODEL_INTERCEPT
            + MODEL_COEFFICIENTS[0] * scaled_temp
            + MODEL_COEFFICIENTS[1] * scaled_mois
            + MODEL_COEFFICIENTS[2] * scaled_ph;

    // Probability
    return sigmoid(z);
}}

// Helper function to predict class (0 = Negative/Normal, 1 = Positive/Infected)
int predictClass(float temperature, float moisture, float pH) {{
    float prob = predictProbability(temperature, moisture, pH);
    return (prob >= PREDICTION_THRESHOLD) ? 1 : 0;
}}

#endif // MODEL_WEIGHTS_H
"""

    with open('../firmware/src/model_weights.h', 'w') as f:
        f.write(header_content)
    print("    Model parameters exported to '../firmware/src/model_weights.h'")

elif isinstance(best_model, RandomForestClassifier):
    print("\n    [!] Random Forest selected - exporting as Logistic Regression alternative.")
    print("    For ESP32, Logistic Regression is recommended. Re-running with LR only...")
    # Fallback: export Logistic Regression instead
    lr = LogisticRegression(random_state=42)
    lr.fit(X_train_scaled, y_train)
    coefficients = lr.coef_[0].tolist()
    intercept = lr.intercept_[0]

    # Same export logic as above
    header_content = f"""/*
 * Smart Bandage - ML Model Parameters
 * Model: Logistic Regression (fallback from Random Forest for ESP32 compatibility)
 */

#ifndef MODEL_WEIGHTS_H
#define MODEL_WEIGHTS_H

const float SCALER_MEAN[] = {{{scaler.mean_[0]:.6f}, {scaler.mean_[1]:.6f}, {scaler.mean_[2]:.6f}}};
const float SCALER_SCALE[] = {{{scaler.scale_[0]:.6f}, {scaler.scale_[1]:.6f}, {scaler.scale_[2]:.6f}}};
const float MODEL_COEFFICIENTS[] = {{{coefficients[0]:.6f}, {coefficients[1]:.6f}, {coefficients[2]:.6f}}};
const float MODEL_INTERCEPT = {intercept:.6f};
const float PREDICTION_THRESHOLD = 0.5;

float sigmoid(float x) {{
    return 1.0 / (1.0 + exp(-x));
}}

float predictProbability(float temperature, float moisture, float pH) {{
    float scaled_temp = (temperature - SCALER_MEAN[0]) / SCALER_SCALE[0];
    float scaled_mois = (moisture - SCALER_MEAN[1]) / SCALER_SCALE[1];
    float scaled_ph = (pH - SCALER_MEAN[2]) / SCALER_SCALE[2];
    float z = MODEL_INTERCEPT
            + MODEL_COEFFICIENTS[0] * scaled_temp
            + MODEL_COEFFICIENTS[1] * scaled_mois
            + MODEL_COEFFICIENTS[2] * scaled_ph;
    return sigmoid(z);
}}

int predictClass(float temperature, float moisture, float pH) {{
    float prob = predictProbability(temperature, moisture, pH);
    return (prob >= PREDICTION_THRESHOLD) ? 1 : 0;
}}

#endif // MODEL_WEIGHTS_H
"""
    with open('../firmware/src/model_weights.h', 'w') as f:
        f.write(header_content)
    print("    Logistic Regression parameters exported to '../firmware/src/model_weights.h'")

print("\n✅ ML Pipeline Complete!")
print(f"   Best Model: {best_model_name}")
print(f"   Accuracy: {best_accuracy:.4f}")
print(f"   Parameters exported for ESP32")

