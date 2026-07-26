"""
Smart Bandage - Export Model Weights for ESP32
Extracts Logistic Regression coefficients and generates Arduino-compatible header file.
Run: python export_weights.py
"""

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from datetime import datetime
import os

# ============================================================
# Configuration
# ============================================================
DATASET_PATH = 'wound_dataset.csv'
OUTPUT_PATH = '../firmware/src/model_weights.h'

print("=" * 60)
print("SMART BANDAGE - EXPORT MODEL WEIGHTS FOR ESP32")
print("=" * 60)

# ============================================================
# 1. Load and Prepare Data
# ============================================================
print("\n[1] Loading dataset...")
df = pd.read_csv(DATASET_PATH)
df['Infected'] = df['Infected'].map({'Negative': 0, 'Positive': 1})

X = df[['Temperature', 'Moisture', 'pH']].values
y = df['Infected'].values

print(f"    Samples: {len(X)}, Features: {X.shape[1]}")

# ============================================================
# 2. Train/Test Split & Scale
# ============================================================
print("\n[2] Training Logistic Regression...")
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)

model = LogisticRegression(random_state=42)
model.fit(X_train_scaled, y_train)

# ============================================================
# 3. Extract Parameters
# ============================================================
coefficients = model.coef_[0]
intercept = model.intercept_[0]
scaler_mean = scaler.mean_
scaler_scale = scaler.scale_

print(f"\n[3] Model Parameters Extracted:")
print(f"    Scaler Mean:      [{scaler_mean[0]:.6f}, {scaler_mean[1]:.6f}, {scaler_mean[2]:.6f}]")
print(f"    Scaler Scale:     [{scaler_scale[0]:.6f}, {scaler_scale[1]:.6f}, {scaler_scale[2]:.6f}]")
print(f"    Coefficients:     [{coefficients[0]:.6f}, {coefficients[1]:.6f}, {coefficients[2]:.6f}]")
print(f"    Intercept:        {intercept:.6f}")

# ============================================================
# 4. Verify with Sample Inference
# ============================================================
print("\n[4] Verifying inference with sample data...")

test_samples = [
    [36.5, 45, 7.0],   # Expected: Negative (low temp, low moisture)
    [39.0, 80, 7.0],   # Expected: Positive (high temp, high moisture)
    [37.8, 65, 7.0],   # Expected: Positive (elevated temp/moisture)
    [37.0, 50, 7.0],   # Expected: Negative (normal)
]

for sample in test_samples:
    # Scale using Python
    scaled = (np.array(sample) - scaler_mean) / scaler_scale
    z = intercept + np.dot(coefficients, scaled)
    prob = 1.0 / (1.0 + np.exp(-z))
    pred = 1 if prob >= 0.5 else 0
    label = "Positive (Infected)" if pred == 1 else "Negative (Normal)"
    print(f"    Temp={sample[0]}, Moist={sample[1]}, pH={sample[2]} -> Prob={prob:.4f}, {label}")

# ============================================================
# 5. Generate Arduino Header File
# ============================================================
print(f"\n[5] Generating Arduino header file...")

header_content = f"""/*
 * Smart Bandage - ML Model Parameters
 * Model: Logistic Regression
 * Exported from Python training pipeline
 * Generated on: {datetime.now()}
 *
 * Feature order: [Temperature, Moisture, pH]
 * Inference: z = INTERCEPT + SUM(COEFF[i] * ((val[i] - MEAN[i]) / SCALE[i]))
 * Probability = 1 / (1 + exp(-z))
 * Prediction = 1 if Probability >= 0.5 else 0
 */

#ifndef MODEL_WEIGHTS_H
#define MODEL_WEIGHTS_H

// Feature scaling parameters (StandardScaler)
const float SCALER_MEAN[] = {{{scaler_mean[0]:.6f}, {scaler_mean[1]:.6f}, {scaler_mean[2]:.6f}}};
const float SCALER_SCALE[] = {{{scaler_scale[0]:.6f}, {scaler_scale[1]:.6f}, {scaler_scale[2]:.6f}}};

// Logistic Regression coefficients [Temperature, Moisture, pH]
const float MODEL_COEFFICIENTS[] = {{{coefficients[0]:.6f}, {coefficients[1]:.6f}, {coefficients[2]:.6f}}};
const float MODEL_INTERCEPT = {intercept:.6f};

// Prediction threshold
const float PREDICTION_THRESHOLD = 0.5;

// Number of features
const int NUM_FEATURES = 3;

/**
 * Sigmoid activation function
 * Maps any real number to [0, 1] range
 */
float sigmoid(float x) {{
    return 1.0 / (1.0 + exp(-x));
}}

/**
 * Predict infection probability (0.0 to 1.0)
 * @param temperature - Wound temperature in Celsius
 * @param moisture - Wound moisture percentage (0-100)
 * @param pH - Wound pH level (use 7.0 as fixed default)
 * @return Probability of infection (0.0 = Normal, 1.0 = Infected)
 */
float predictProbability(float temperature, float moisture, float pH) {{
    // Scale features using StandardScaler parameters
    float scaled_temp = (temperature - SCALER_MEAN[0]) / SCALER_SCALE[0];
    float scaled_mois = (moisture - SCALER_MEAN[1]) / SCALER_SCALE[1];
    float scaled_ph   = (pH - SCALER_MEAN[2]) / SCALER_SCALE[2];

    // Linear combination: z = intercept + sum(coeff_i * scaled_feature_i)
    float z = MODEL_INTERCEPT
            + MODEL_COEFFICIENTS[0] * scaled_temp
            + MODEL_COEFFICIENTS[1] * scaled_mois
            + MODEL_COEFFICIENTS[2] * scaled_ph;

    // Apply sigmoid to get probability
    return sigmoid(z);
}}

/**
 * Predict infection class
 * @param temperature - Wound temperature in Celsius
 * @param moisture - Wound moisture percentage (0-100)
 * @param pH - Wound pH level
 * @return 0 = Negative (Normal), 1 = Positive (Infected)
 */
int predictClass(float temperature, float moisture, float pH) {{
    float prob = predictProbability(temperature, moisture, pH);
    return (prob >= PREDICTION_THRESHOLD) ? 1 : 0;
}}

#endif // MODEL_WEIGHTS_H
"""

# Write header file
os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
with open(OUTPUT_PATH, 'w') as f:
    f.write(header_content)

print(f"    Header file saved to: {OUTPUT_PATH}")

# ============================================================
# 6. Summary
# ============================================================
print("\n" + "=" * 60)
print("EXPORT COMPLETE")
print("=" * 60)
print(f"  Model:     Logistic Regression")
print(f"  Features:  Temperature, Moisture, pH")
print(f"  Output:    {OUTPUT_PATH}")
print(f"\n  To use in Arduino:")
print(f"  1. Include: #include \"model_weights.h\"")
print(f"  2. Predict: float prob = predictProbability(temp, moist, ph);")
print(f"  3. Class:   int result = predictClass(temp, moist, ph);")
print("=" * 60)

