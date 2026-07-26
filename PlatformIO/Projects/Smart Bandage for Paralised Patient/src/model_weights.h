/*
 * Smart Bandage - ML Model Parameters
 * Model: Logistic Regression
 * Retrained on 1100 synthetic wound samples
 * Exported from Python training pipeline
 * Generated on: 2026-07-25
 */

#ifndef MODEL_WEIGHTS_H
#define MODEL_WEIGHTS_H

// Feature scaling parameters (StandardScaler)
const float SCALER_MEAN[] = {37.649432, 60.065455, 7.333977};
const float SCALER_SCALE[] = {1.251018, 15.923950, 0.518668};

// Logistic Regression coefficients [Temperature, Moisture, pH]
const float MODEL_COEFFICIENTS[] = {3.306440, 4.014436, 1.544126};
const float MODEL_INTERCEPT = 0.358842;

// Prediction threshold
const float PREDICTION_THRESHOLD = 0.5;

// Helper function for sigmoid activation
float sigmoid(float x) {
    return 1.0 / (1.0 + exp(-x));
}

// Helper function to predict infection probability
float predictProbability(float temperature, float moisture, float pH) {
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
}

// Helper function to predict class (0 = Negative/Normal, 1 = Positive/Infected)
int predictClass(float temperature, float moisture, float pH) {
    float prob = predictProbability(temperature, moisture, pH);
    return (prob >= PREDICTION_THRESHOLD) ? 1 : 0;
}

#endif // MODEL_WEIGHTS_H
