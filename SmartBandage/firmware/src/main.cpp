/*
 * Smart Bandage - AI-Powered Wound Infection Monitoring System
 * ESP32 Firmware
 *
 * Sensors:
 *   - DS18B20 Temperature Sensor (GPIO 4)
 *   - Moisture Sensor (GPIO 34 - ADC)
 *   - pH = 7.0 (fixed, architecture ready for real sensor)
 *
 * Display:
 *   - 16x2 I2C LCD (0x27, SDA=21, SCL=22)
 *
 * Cloud:
 *   - Firebase Firestore
 *
 * ML:
 *   - Logistic Regression inference on ESP32
 *   - Model parameters from model_weights.h
 *
 * Sampling Interval: 15 seconds
 */

#include <Arduino.h>
#include <WiFi.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <DHT.h>
#include <Firebase_ESP_Client.h>
#include "addons/TokenHelper.h"
#include "model_weights.h"

// ============================================================
// WiFi Credentials
// ============================================================
#define WIFI_SSID "realme C71"
#define WIFI_PASSWORD "abc1234567890"

// ============================================================
// Firebase Configuration
// ============================================================
#define FIREBASE_API_KEY "AIzaSyDTpm8LPsGdt21bDK_BCMLCA-P2wZ1bPvo"
#define FIREBASE_USER_EMAIL "ahmedhasib2224@gmail.com"
#define FIREBASE_USER_PASSWORD "hasibhak@321432"
#define FIREBASE_PROJECT_ID "jucsesports-33de7"

// Patient ID for this device
#define PATIENT_ID "PATIENT_001"

// ============================================================
// Pin Definitions
// ============================================================
#define TEMP_SENSOR_PIN 15      // DS18B20 Data pin
#define MOISTURE_SENSOR_PIN 34 // Moisture sensor (ADC)
#define SDA_PIN 21             // I2C SDA
#define SCL_PIN 22             // I2C SCL

// ============================================================
// Global Objects
// ============================================================
#define DHTTYPE DHT11
DHT dht(TEMP_SENSOR_PIN, DHTTYPE);
LiquidCrystal_I2C lcd(0x27, 16, 2);

FirebaseData fbdo;
FirebaseAuth auth;
FirebaseConfig config;
bool signupOK = false;

// ============================================================
// Variables
// ============================================================
float temperature = 0.0;
float moisture = 0.0;
float pH = 7.0;  // Fixed pH value
float probability = 0.0;
int prediction = 0;  // 0 = Negative, 1 = Positive
unsigned long lastReadingTime = 0;
const unsigned long READING_INTERVAL = 15000;  // 15 seconds
int lcdScreen = 0;
unsigned long lastLCDSwitch = 0;
const unsigned long LCD_SWITCH_INTERVAL = 3000;  // 3 seconds

// Retry tracking
int uploadRetryCount = 0;
const int MAX_RETRIES = 3;
unsigned long lastRetryTime = 0;
const unsigned long RETRY_INTERVAL = 10000;  // 10 seconds between retries
bool pendingUpload = false;
float pendingTemp = 0.0;
float pendingMoisture = 0.0;
float pendingPH = 0.0;
float pendingProbability = 0.0;
int pendingPrediction = 0;

// NTP time sync flag
bool timeSynced = false;
bool hasLCD = false;

// ============================================================
// Forward Declarations
// ============================================================
void connectWiFi();
void initFirebase();
bool syncNTPTime();
void readSensors();
void performPrediction();
void updateLCD();
bool uploadToFirebase(float temp, float moist, float phVal, float prob, int pred);
bool uploadPendingData();
String getPredictionLabel(int pred);

// ============================================================
// Setup
// ============================================================
void setup() {
    Serial.begin(115200);
    Serial.println("\n========================================");
    Serial.println("Smart Bandage - Wound Monitoring System");
    Serial.println("========================================\n");

    // Initialize I2C LCD
    Serial.println("[DEBUG] Initializing I2C Wire on SDA=21, SCL=22...");
    Wire.begin(SDA_PIN, SCL_PIN);
    
    Serial.println("[DEBUG] Scanning I2C bus for devices...");
    for (byte address = 1; address < 127; address++) {
        Wire.beginTransmission(address);
        byte err = Wire.endTransmission();
        if (err == 0) {
            Serial.printf("[DEBUG] I2C device found at address 0x%02X\n", address);
        }
    }

    Serial.println("[DEBUG] Checking for LCD at I2C address 0x27...");
    Wire.beginTransmission(0x27);
    byte error = Wire.endTransmission();
    
    hasLCD = (error == 0);
    
    if (hasLCD) {
        Serial.println("[OK] LCD found at 0x27. Initializing...");
        lcd.init();
        lcd.backlight();
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("Smart Bandage");
        lcd.setCursor(0, 1);
        lcd.print("Initializing...");
        Serial.println("[DEBUG] LCD screen printed. Delaying 2s...");
        delay(2000);
    } else {
        Serial.println("[WARN] LCD not detected at 0x27. Operating in headless mode.");
    }

    // Initialize Temperature Sensor (DHT11)
    Serial.println("[DEBUG] Initializing DHT11 temp sensor...");
    dht.begin();
    Serial.println("[OK] DHT11 Temperature Sensor initialized");

    // Initialize Moisture Sensor Pin
    Serial.println("[DEBUG] Initializing moisture sensor pin...");
    pinMode(MOISTURE_SENSOR_PIN, INPUT);
    Serial.println("[OK] Moisture Sensor initialized");

    // Connect to WiFi
    Serial.println("[DEBUG] Connecting to WiFi...");
    connectWiFi();

    // Initialize Firebase
    initFirebase();

    // Sync NTP time (needed for Firestore timestamps)
    syncNTPTime();

    // Initial reading
    readSensors();
    performPrediction();

    // Show results
    Serial.println("\n--- Initial Reading ---");
    Serial.printf("Temperature: %.1f C\n", temperature);
    Serial.printf("Moisture: %.0f%%\n", moisture);
    Serial.printf("pH: %.1f\n", pH);
    Serial.printf("Probability: %.2f%%\n", probability * 100);
    Serial.printf("Prediction: %s\n", getPredictionLabel(prediction).c_str());
    Serial.println("----------------------\n");

    lastReadingTime = millis();
}

// ============================================================
// Main Loop
// ============================================================
void loop() {
    unsigned long currentTime = millis();

    // Check if it's time for a new reading (every 15 seconds)
    if (currentTime - lastReadingTime >= READING_INTERVAL) {
        readSensors();
        performPrediction();

        // Print to Serial
        Serial.printf("[READING] Temp: %.1fC | Moist: %.0f%% | pH: %.1f | Prob: %.2f%% | %s\n",
                      temperature, moisture, pH, probability * 100,
                      getPredictionLabel(prediction).c_str());

        // Upload to Firebase
        bool success = uploadToFirebase(temperature, moisture, pH, probability, prediction);
        if (!success) {
            // Store as pending for retry
            pendingUpload = true;
            pendingTemp = temperature;
            pendingMoisture = moisture;
            pendingPH = pH;
            pendingProbability = probability;
            pendingPrediction = prediction;
            uploadRetryCount = 0;
            lastRetryTime = currentTime;
            Serial.println("[RETRY] Stored pending upload for retry");
        }

        lastReadingTime = currentTime;
    }

    // Handle pending upload retry
    if (pendingUpload && (currentTime - lastRetryTime >= RETRY_INTERVAL) && uploadRetryCount < MAX_RETRIES) {
        uploadRetryCount++;
        lastRetryTime = currentTime;
        Serial.printf("[RETRY] Attempt %d of %d...\n", uploadRetryCount, MAX_RETRIES);

        bool success = uploadToFirebase(pendingTemp, pendingMoisture, pendingPH, pendingProbability, pendingPrediction);
        if (success) {
            pendingUpload = false;
            uploadRetryCount = 0;
            Serial.println("[RETRY] Pending upload succeeded!");
        } else if (uploadRetryCount >= MAX_RETRIES) {
            Serial.println("[RETRY] Max retries reached. Data will be overwritten by next reading.");
            pendingUpload = false;
        }
    }

    // Update LCD display (alternates every 3 seconds)
    updateLCD();
}

// ============================================================
// Connect to WiFi
// ============================================================
void connectWiFi() {
    Serial.print("Connecting to WiFi");
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("Connecting WiFi");

    WiFi.mode(WIFI_STA);
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 40) {
        delay(500);
        Serial.print(".");
        lcd.setCursor(attempts % 16, 1);
        lcd.print(".");
        attempts++;
    }

    Serial.println();
    if (WiFi.status() == WL_CONNECTED) {
        Serial.printf("[OK] WiFi Connected! IP: %s\n", WiFi.localIP().toString().c_str());
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("WiFi Connected!");
        lcd.setCursor(0, 1);
        lcd.print(WiFi.localIP().toString().substring(0, 14));
        delay(2000);
    } else {
        Serial.println("[FAIL] WiFi Connection Failed!");
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("WiFi Failed!");
        lcd.setCursor(0, 1);
        lcd.print("Check Credentials");
        delay(3000);
    }
}

// ============================================================
// Initialize Firebase
// ============================================================
void initFirebase() {
    Serial.print("Initializing Firebase...");

    config.api_key = FIREBASE_API_KEY;
    auth.user.email = FIREBASE_USER_EMAIL;
    auth.user.password = FIREBASE_USER_PASSWORD;

    Firebase.reconnectWiFi(true);
    fbdo.setResponseSize(4096);

    // Assign the auth and config
    Firebase.begin(&config, &auth);

    // Wait for authentication
    unsigned long ms = millis();
    while (!Firebase.ready() && (millis() - ms < 15000)) {
        Serial.print(".");
        delay(500);
    }

    if (Firebase.ready()) {
        signupOK = true;
        Serial.println(" [OK] Firebase ready");
    } else {
        Serial.println(" [WARN] Firebase not ready, will retry on each upload");
    }
}

// ============================================================
// Sync NTP Time
// ============================================================
bool syncNTPTime() {
    Serial.print("Syncing NTP time...");
    lcd.clear();
    lcd.setCursor(0, 0);
    lcd.print("Syncing Time...");

    configTime(0, 0, "pool.ntp.org", "time.nist.gov");
    
    time_t now = time(nullptr);
    int attempts = 0;
    while (now < 100000 && attempts < 20) {  // Wait until time is > Jan 1 1970
        delay(500);
        Serial.print(".");
        now = time(nullptr);
        attempts++;
    }

    if (now >= 100000) {
        timeSynced = true;
        struct tm timeinfo;
        gmtime_r(&now, &timeinfo);
        Serial.printf(" [OK] Time: %04d-%02d-%02d %02d:%02d:%02d UTC\n",
                      timeinfo.tm_year + 1900, timeinfo.tm_mon + 1, timeinfo.tm_mday,
                      timeinfo.tm_hour, timeinfo.tm_min, timeinfo.tm_sec);
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("Time Synced!");
        delay(1000);
        return true;
    } else {
        Serial.println(" [WARN] NTP sync failed, using fallback timestamp");
        lcd.clear();
        lcd.setCursor(0, 0);
        lcd.print("Time Sync Fail");
        delay(1000);
        return false;
    }
}

// ============================================================
// Read Sensors
// ============================================================
void readSensors() {
    // --- Read Temperature (DHT11) ---
    temperature = dht.readTemperature();

    // Check if reading is valid
    if (isnan(temperature)) {
        Serial.println("[WARN] Temperature sensor reading failed!");
        temperature = 0.0;
    }

    // --- Read Moisture ---
    int rawMoisture = analogRead(MOISTURE_SENSOR_PIN);
    // Convert ADC reading to percentage
    // ADC range: 0-4095 (12-bit)
    // Dry: ~3000+, Wet: ~1000- (inverted)
    moisture = map(rawMoisture, 1000, 3000, 100, 0);
    moisture = constrain(moisture, 0, 100);

    // --- pH is fixed at 7.0 ---
    pH = 7.0;

    Serial.printf("[SENSORS] Temp: %.1fC | Raw Moisture: %d | Moisture: %.0f%% | pH: %.1f\n",
                  temperature, rawMoisture, moisture, pH);
}

// ============================================================
// Perform ML Prediction
// ============================================================
void performPrediction() {
    prediction = predictClass(temperature, moisture, pH);
    probability = predictProbability(temperature, moisture, pH);
}

// ============================================================
// Update LCD Display (alternating screens)
// ============================================================
void updateLCD() {
    if (!hasLCD) return;
    unsigned long currentTime = millis();

    if (currentTime - lastLCDSwitch >= LCD_SWITCH_INTERVAL) {
        lcdScreen = (lcdScreen + 1) % 2;
        lastLCDSwitch = currentTime;
        lcd.clear();

        if (lcdScreen == 0) {
            // Screen 1: Temperature and Moisture
            lcd.setCursor(0, 0);
            lcd.print("Temp:");
            lcd.print(temperature, 1);
            lcd.print("C");

            lcd.setCursor(0, 1);
            lcd.print("Moi:");
            lcd.print(moisture, 0);
            lcd.print("%");

        } else {
            // Screen 2: pH and Prediction
            lcd.setCursor(0, 0);
            lcd.print("pH:");
            lcd.print(pH, 1);

            lcd.setCursor(0, 1);
            if (prediction == 1) {
                lcd.print("POSITIVE");
            } else {
                lcd.print("Negative");
            }
        }
    }
}

// ============================================================
// Upload Data to Firebase Firestore
// ============================================================
bool uploadToFirebase(float temp, float moist, float phVal, float prob, int pred) {
    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("[FIREBASE] WiFi not connected, skipping upload");
        return false;
    }

    if (!Firebase.ready()) {
        Serial.println("[FIREBASE] Firebase not ready, re-initializing...");
        initFirebase();
        if (!Firebase.ready()) {
            Serial.println("[FIREBASE] Firebase still not ready");
            return false;
        }
    }

    Serial.println("[FIREBASE] Uploading sensor data to Firestore...");

    // Get current UTC time
    time_t now = time(nullptr);
    struct tm timeinfo;
    char timeStr[30];

    if (now >= 100000 && gmtime_r(&now, &timeinfo) != NULL) {
        strftime(timeStr, sizeof(timeStr), "%Y-%m-%dT%H:%M:%SZ", &timeinfo);
    } else {
        // Fallback: use device uptime as timestamp
        snprintf(timeStr, sizeof(timeStr), "1970-01-01T00:%02d:%02dZ", 
                 (millis() / 60000) % 60, (millis() / 1000) % 60);
        Serial.println("[FIREBASE] Using fallback timestamp (NTP not synced)");
    }

    // Build Firestore document content
    FirebaseJson content;

    // Add fields in Firestore REST API format
    content.set("fields/temperature/doubleValue", temp);
    content.set("fields/moisture/doubleValue", moist);
    content.set("fields/ph/doubleValue", phVal);
    content.set("fields/probability/doubleValue", prob);
    content.set("fields/prediction/integerValue", pred);
    content.set("fields/patient_id/stringValue", PATIENT_ID);
    content.set("fields/timestamp/timestampValue", timeStr);

    // Create document path: flat document in sensor_data root collection
    String documentPath = "sensor_data/" + String(PATIENT_ID) + "_" + String(now);

    // Create Firestore document
    if (Firebase.Firestore.createDocument(&fbdo, FIREBASE_PROJECT_ID, "", documentPath.c_str(), content.raw())) {
        Serial.printf("[FIREBASE] Upload OK: Temp=%.1f, Moist=%.0f, pH=%.1f, Prob=%.2f, Pred=%d, Time=%s\n",
                      temp, moist, phVal, prob, pred, timeStr);
        return true;
    } else {
        Serial.printf("[FIREBASE] Upload FAILED: %s\n", fbdo.errorReason().c_str());
        return false;
    }
}

// ============================================================
// Helper Functions
// ============================================================
String getPredictionLabel(int pred) {
    return (pred == 1) ? "Positive (Infected)" : "Negative (Normal)";
}

