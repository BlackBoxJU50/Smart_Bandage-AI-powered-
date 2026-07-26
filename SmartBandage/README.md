# Smart Bandage - AI-Powered Wound Infection Monitoring System

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Platform](https://img.shields.io/badge/platform-ESP32%20%7C%20Flutter%20%7C%20Django-green)
![ML](https://img.shields.io/badge/ML-Logistic%20Regression-orange)
![Firebase](https://img.shields.io/badge/Firebase-Auth%20%7C%20Firestore-yellow)

A complete IoT-based Smart Bandage system that continuously monitors a patient's wound condition using sensors connected to an ESP32, predicts infections using Machine Learning, and displays results on an LCD, Flutter mobile app, and Django Doctor Dashboard.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    HARDWARE LAYER                            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                   │
│  │ DS18B20  │  │ Moisture │  │ pH=7.0  │                   │
│  │ Temp Sens│  │  Sensor  │  │ (Fixed)  │                   │
│  └────┬─────┘  └────┬─────┘  └──────────┘                   │
│       │              │                                       │
│       └──────┬───────┘                                       │
│              │                                                │
│         ┌────▼────┐                                           │
│         │  ESP32  │  (ML Inference + LCD Display)            │
│         └────┬────┘                                           │
│              │                                                │
├──────────────┼────────────────────────────────────────────────┤
│              │        CLOUD LAYER                             │
│         ┌────▼────┐                                           │
│         │ Firebase │  (Firestore + Auth + FCM)                │
│         └────┬────┘                                           │
│              │                                                │
├──────────────┼────────────────────────────────────────────────┤
│       ┌──────┴──────┐          ┌──────────────┐              │
│       │    Flutter  │          │    Django    │              │
│       │ Guardian App│          │ Doctor Portal│              │
│       └─────────────┘          └──────────────┘              │
│        (Patient Side)            (Doctor Side)                │
└─────────────────────────────────────────────────────────────┘
```

---

## 📋 Features

### ✅ Hardware (ESP32)
- DS18B20 temperature sensor reading
- Moisture sensor reading (0-100%)
- Fixed pH = 7.0 (architecture ready for real sensor)
- **ML Inference** on-device using Logistic Regression
- 16x2 I2C LCD display (alternating screens every 3 seconds)
- WiFi connectivity for cloud sync
- 15-second sampling interval

### ✅ Machine Learning
- Dataset: Temperature, Moisture, pH → Infected/Normal
- Models compared: Logistic Regression, Random Forest, Decision Tree, SVM
- **Best Model: Logistic Regression** (Accuracy: 90%)
- Features: Scaling, Train/Test split, Full metrics
- Coefficients exported for ESP32 inference (no sklearn needed on device)
- Automatic fallback for complex models

### ✅ Flutter Guardian App
- **Firebase Authentication** (Email/Password Login & Signup)
- **Dashboard**: Real-time sensor data, prediction status, probability
- **Color-coded status**: Green (Healthy), Red (Infection detected)
- **Doctor Comments**: View recommendations from doctor
- **History**: Previous readings list
- **Profile**: Guardian and patient info, logout

### ✅ Django Doctor Portal
- **Doctor Authentication** (Login/Logout)
- **Dashboard**: All patients with live status cards
- **Patient Detail**: Full vitals, prediction, history graph
- **Comment System**: Add observations, prescribe medicine
- **Search & Filter**: By name, ID, status (Healthy/Warning/Critical)
- **Export Reports**: Download patient data as text file
- **REST API**: JSON endpoints for patient and sensor data

### ✅ Firebase Integration
- Authentication (Email/Password)
- Cloud Firestore collections: `users`, `patients`, `sensor_data`, `doctor_comments`
- Comprehensive security rules
- Real-time data sync between ESP32 → Firebase → Flutter → Django

---

## 📁 Project Structure

```
SmartBandage/
├── firmware/                    # ESP32 Arduino firmware
│   └── src/
│       ├── main.cpp            # Main firmware with sensors, LCD, ML, Firebase
│       └── model_weights.h     # ML model coefficients for ESP32 inference
│
├── ml/                         # Machine Learning pipeline
│   ├── wound_dataset.csv       # 100 samples: Temperature, Moisture, pH
│   ├── train_model.py          # Train & compare 4 models
│   ├── evaluate.py             # Standalone evaluation with metrics & plots
│   ├── export_weights.py       # Export model for Arduino
│   ├── confusion_matrix.png    # Confusion matrix visualization
│   └── evaluation_results.json # Model performance metrics
│
├── flutter_app/                # Flutter Guardian Mobile App
│   ├── lib/
│   │   ├── main.dart           # App entry point with routing
│   │   ├── services/
│   │   │   └── firebase_service.dart   # Auth, Firestore CRUD, FCM
│   │   └── screens/
│   │       ├── login_screen.dart       # Firebase Auth login
│   │       ├── signup_screen.dart      # Guardian registration
│   │       ├── dashboard_screen.dart   # Real-time sensor dashboard
│   │       ├── history_screen.dart     # Reading history
│   │       └── profile_screen.dart     # User profile & logout
│   └── pubspec.yaml            # Dependencies
│
├── django_server/              # Django Doctor Web Dashboard
│   ├── manage.py
│   ├── smart_bandage_django/   # Django project settings
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   └── dashboard/              # Doctor dashboard app
│       ├── views.py            # All views, Firebase integration, APIs
│       ├── urls.py              # URL routing
│       └── templates/dashboard/
│           ├── base.html               # Bootstrap 5 layout
│           ├── login.html               # Doctor login
│           ├── dashboard.html           # Patient list with stats
│           ├── patient_detail.html      # Full patient view with chart
│           └── 404.html                 # Not found page
│
├── firebase/                   # Firebase configuration
│   ├── firebase_config.h       # ESP32 Firebase credentials
│   ├── firestore.rules         # Firestore security rules
│   └── FIREBASE_SETUP_GUIDE.md # Full Firebase setup instructions
│
├── docs/                       # Documentation
├── TODO.md                     # Progress tracker
└── README.md                   # This file
```

---

## 🚀 Getting Started

### Prerequisites

| Component | Requirement |
|-----------|------------|
| ESP32 | DevKit V1 with Arduino IDE or PlatformIO |
| Sensors | DS18B20, Moisture sensor, 16x2 I2C LCD |
| Python | 3.8+ with scikit-learn, pandas, numpy, matplotlib |
| Flutter | 3.0+ with Dart SDK |
| Python | 3.8+ for Django (django, firebase-admin) |
| Firebase | Project with Authentication & Firestore enabled |

### 1️⃣ Machine Learning Pipeline

```bash
cd SmartBandage/ml

# Install dependencies
pip install scikit-learn pandas numpy matplotlib

# Train model (compares Logistic Regression, Random Forest, Decision Tree, SVM)
python train_model.py

# Evaluate model performance
python evaluate.py

# Export weights for ESP32
python export_weights.py
```

### 2️⃣ ESP32 Firmware

1. Open the PlatformIO project at:
   `Smart Bandage for Paralised Patient/`

2. Update `platformio.ini` libraries:
```ini
lib_deps = 
    adafruit/DHT sensor library@^1.4.4
    paulstoffregen/OneWire@^2.3.7
    milesburton/DallasTemperature@^3.11.0
    marcoschwartz/LiquidCrystal_I2C@^1.1.4
    mobizt/Firebase_ESP_Client@^4.4.16
```

3. Update WiFi and Firebase credentials in `src/main.cpp`:
```cpp
#define WIFI_SSID "YOUR_WIFI"
#define WIFI_PASSWORD "YOUR_PASSWORD"
#define FIREBASE_USER_EMAIL "esp32@smartbandage.com"
#define FIREBASE_USER_PASSWORD "SmartBandage123"
```

4. Upload to ESP32

### 3️⃣ Flutter Guardian App

```bash
cd SmartBandage/flutter_app

# Install dependencies
flutter pub get

# Add google-services.json (Android) / GoogleService-Info.plist (iOS)

# Run the app
flutter run
```

> **Note:** Create a Firebase project, download config files, and place them in the appropriate directories.

### 4️⃣ Django Doctor Dashboard

```bash
cd SmartBandage/django_server

# Install dependencies
pip install django firebase-admin

# Run migrations
python manage.py migrate

# Create superuser (doctor)
python manage.py createsuperuser

# Run server
python manage.py runserver
```

Visit: `http://localhost:8000`

### 5️⃣ Firebase Setup

1. Create Firebase project at [console.firebase.google.com](https://console.firebase.google.com)
2. Enable **Authentication** → Email/Password
3. Enable **Cloud Firestore**
4. Create users:
   - ESP32 device: `esp32@smartbandage.com`
   - Doctor: `doctor@smartbandage.com`
   - Guardian: `guardian@smartbandage.com`
5. Deploy security rules from `firebase/firestore.rules`
6. See `firebase/FIREBASE_SETUP_GUIDE.md` for full details

---

## 🔧 Hardware Pin Connections

| Component | ESP32 Pin |
|-----------|-----------|
| DS18B20 Data | GPIO 4 |
| Moisture Sensor (ADC) | GPIO 34 |
| I2C LCD SDA | GPIO 21 |
| I2C LCD SCL | GPIO 22 |
| I2C LCD Address | 0x27 |

---

## 📊 ML Model Performance

| Model | Accuracy | Precision | Recall | F1 Score |
|-------|----------|-----------|--------|----------|
| **Logistic Regression** | **90%** | **0.90** | **0.90** | **0.90** |
| Random Forest | 90% | 0.90 | 0.90 | 0.90 |
| Decision Tree | 90% | 0.90 | 0.90 | 0.90 |
| SVM | 90% | 0.90 | 0.90 | 0.90 |

**Best Model:** Logistic Regression (selected for ESP32 deployment due to simplicity)

### Inference on ESP32
```cpp
#include "model_weights.h"

float temp = 37.8;
float moist = 65.0;
float ph = 7.0;

float probability = predictProbability(temp, moist, ph);  // 0.0 - 1.0
int prediction = predictClass(temp, moist, ph);            // 0 = Normal, 1 = Infected
```

---

## 🔄 Data Flow

```
DS18B20 ---> ESP32 ---> ML Prediction ---> LCD Display
   |            |                              |
Moisture        |                              |
   |            |                              |
pH=7.0  Firebase Firestore                     |
              |                                |
         ┌────┴────┐                           |
         |         |                           |
   Flutter App  Django Dashboard               |
   (Guardian)   (Doctor)                       |
```

---

## 🔒 Security

- **Firestore Security Rules**: Role-based access control
  - Guardians: Read/write own patient data
  - Doctors: Read all patients, write comments
  - ESP32: Write sensor data only (device account)
- **Authentication**: Firebase Auth with Email/Password
- **ESP32**: Dedicated device account with minimal permissions

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is for educational and research purposes.

---

## 🙏 Acknowledgments

- PlatformIO for ESP32 development
- Flutter team for cross-platform framework
- Django community for web framework
- Firebase for backend infrastructure
- scikit-learn for ML algorithms

---

## 📞 Support

For issues, questions, or contributions, please open an issue or contact the development team.

---

*Smart Bandage - AI-Powered Wound Infection Monitoring System v1.0*
