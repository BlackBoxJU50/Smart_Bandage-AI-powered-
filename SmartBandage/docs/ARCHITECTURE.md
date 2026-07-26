# Smart Bandage - System Architecture

## Architecture Diagram (Text-Based)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         HARDWARE LAYER                                      │
│                                                                             │
│  ┌──────────────────┐   ┌──────────────────┐   ┌──────────────────────┐   │
│  │   DS18B20 Temp   │   │  Moisture Sensor │   │  pH = 7.0 (Fixed)   │   │
│  │   (GPIO 4)       │   │  (GPIO 34 - ADC) │   │  (Architecture Ready) │   │
│  └────────┬─────────┘   └────────┬─────────┘   └──────────────────────┘   │
│           │                      │                                         │
│           └──────────┬───────────┘                                         │
│                      │                                                     │
│              ┌───────▼────────┐                                            │
│              │     ESP32      │                                            │
│              │  DevKit V1     │                                            │
│              │                │                                            │
│              │  ┌──────────┐  │                                            │
│              │  │ ML Model │  │  Logistic Regression Inference             │
│              │  │ Inference│  │                                            │
│              │  └──────────┘  │                                            │
│              │                │                                            │
│              │  ┌──────────┐  │                                            │
│              │  │ 16x2 LCD │  │  I2C (0x27, SDA=21, SCL=22)              │
│              │  │  Display │  │  Screen 1: Temp/Moisture                  │
│              │  └──────────┘  │  Screen 2: pH/Prediction                  │
│              │                │                                            │
│              │  ┌──────────┐  │                                            │
│              │  │   WiFi   │  │  HTTP/HTTPS                                │
│              │  └──────────┘  │                                            │
│              └───────┬────────┘                                            │
│                      │                                                     │
├──────────────────────┼─────────────────────────────────────────────────────┤
│                      │            CLOUD LAYER                              │
│              ┌───────▼────────┐                                            │
│              │    Firebase    │                                            │
│              │                │                                            │
│              │  ┌──────────┐  │                                            │
│              │  │   Auth   │  │  Email/Password Authentication             │
│              │  └──────────┘  │                                            │
│              │  ┌──────────┐  │                                            │
│              │  │Firestore │  │  Collections:                              │
│              │  │ Database │  │    users/{uid}                             │
│              │  └──────────┘  │    patients/{patient_id}                   │
│              │                │    sensor_data/{doc}                       │
│              │  ┌──────────┐  │    doctor_comments/{doc}                   │
│              │  │    FCM   │  │  Push Notifications                        │
│              │  └──────────┘  │                                            │
│              └───────┬────────┘                                            │
│                      │                                                     │
├──────────────────────┼─────────────────────────────────────────────────────┤
│                      │            APPLICATION LAYER                        │
│                      │                                                     │
│        ┌─────────────┴─────────────┐          ┌────────────────────┐      │
│        │   Flutter Guardian App    │          │  Django Doctor     │      │
│        │                           │          │  Dashboard         │      │
│        │  ┌─────────────────────┐  │          │                    │      │
│        │  │ Login / Signup      │  │          │  ┌──────────────┐  │      │
│        │  │ (Firebase Auth)     │  │          │  │ Doctor Login │  │      │
│        │  └─────────────────────┘  │          │  └──────────────┘  │      │
│        │  ┌─────────────────────┐  │          │  ┌──────────────┐  │      │
│        │  │ Dashboard           │  │          │  │ Patient List │  │      │
│        │  │ - Live Sensor Data  │  │          │  │ - Status     │  │      │
│        │  │ - Prediction Status │  │          │  │ - Filter     │  │      │
│        │  │ - Probability Gauge │  │          │  │ - Search     │  │      │
│        │  └─────────────────────┘  │          │  └──────────────┘  │      │
│        │  ┌─────────────────────┐  │          │  ┌──────────────┐  │      │
│        │  │ History             │  │          │  │ Patient      │  │      │
│        │  │ - Past Readings     │  │          │  │ Detail       │  │      │
│        │  │ - Trend View        │  │          │  │ - Graph      │  │      │
│        │  └─────────────────────┘  │          │  │ - Comments   │  │      │
│        │  ┌─────────────────────┐  │          │  │ - Export     │  │      │
│        │  │ Profile             │  │          │  └──────────────┘  │      │
│        │  │ - Patient Info      │  │          │                    │      │
│        │  │ - Logout            │  │          │  Bootstrap 5 UI    │      │
│        │  └─────────────────────┘  │          │                    │      │
│        │                           │          │  Chart.js Graphs   │      │
│        │  Material Design 3 UI     │          │                    │      │
│        └───────────────────────────┘          └────────────────────┘      │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

## ⚙️ Data Flow

```
Step 1: Sensor Reading (Every 15 seconds)
  DS18B20 ──> Temperature (°C)
  Moisture ──> Moisture (%)
  pH = 7.0 (fixed)

Step 2: ML Inference (On ESP32)
  Features: [Temperature, Moisture, pH]
  Scaling: (value - mean) / scale
  Linear: z = intercept + Σ(coeff_i × scaled_i)
  Sigmoid: probability = 1 / (1 + e^(-z))
  Class: probability >= 0.5 ? Positive : Negative

Step 3: LCD Display (Alternating)
  Screen 1 (3s): Temp:37.8C   Moist:65%
  Screen 2 (3s): pH:7.0       Positive/Negative

Step 4: Cloud Upload
  ESP32 ──HTTPS──> Firebase Firestore
    Fields: temperature, moisture, ph, prediction, probability, timestamp

Step 5: Real-time Sync
  Firebase ──> Flutter Guardian App
  Firebase ──> Django Doctor Dashboard

Step 6: Doctor Interaction
  Django Dashboard ──> Write Comment ──> Firebase
  Firebase ──> Flutter Guardian App (Comment appears instantly)

Step 7: Notifications
  ESP32 detects Positive ──> Firebase ──> FCM ──> Flutter App
  Alert: "Possible Infection Detected. Please Contact Your Doctor."
```

## 🗄️ Database Schema

### Firestore Collections

#### `users/{uid}`
| Field | Type | Description |
|-------|------|-------------|
| name | string | User's full name |
| email | string | User's email address |
| role | string | "guardian" or "doctor" |
| phone | string? | Optional phone number |
| created_at | timestamp | Account creation time |

#### `patients/{patient_id}`
| Field | Type | Description |
|-------|------|-------------|
| patient_id | string | Unique patient identifier |
| name | string | Patient's full name |
| age | number | Patient's age |
| guardian_id | string | UID of guardian user |
| doctor_id | string? | UID of assigned doctor |
| condition | string | Medical condition description |
| notes | string? | Additional notes |
| created_at | timestamp | Record creation time |

#### `sensor_data/{doc_id}`
| Field | Type | Description |
|-------|------|-------------|
| patient_id | string | Patient this data belongs to |
| temperature | number | Wound temperature (°C) |
| moisture | number | Wound moisture level (0-100%) |
| ph | number | Wound pH level (default 7.0) |
| prediction | number | 0 = Normal, 1 = Infected |
| probability | number | Infection probability (0.0-1.0) |
| timestamp | timestamp | When reading was taken |

#### `doctor_comments/{comment_id}`
| Field | Type | Description |
|-------|------|-------------|
| patient_id | string | Patient this comment is for |
| doctor_id | string | UID of commenting doctor |
| doctor_name | string | Display name of doctor |
| comment | string | Clinical observations |
| medicine | string? | Prescribed medicine |
| notes | string? | Additional notes |
| timestamp | timestamp | When comment was added |

## 🔐 Security Rules

```
- Users: Read/write own profile
- Patients: Guardians manage their patients, doctors can read all
- Sensor Data: ESP32 device writes, guardians read own patient, doctors read all
- Doctor Comments: Doctors create/update their comments, guardians read
```

## 📡 API Endpoints

### Django REST API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/login/` | GET/POST | Doctor authentication |
| `/logout/` | GET | Doctor logout |
| `/dashboard/` | GET | Main dashboard (patients list) |
| `/patient/{id}/` | GET | Patient detail view |
| `/patient/{id}/comment/` | POST | Add doctor comment |
| `/patient/{id}/export/` | GET | Export patient report |
| `/api/patients/` | GET | JSON: all patients |
| `/api/sensor_data/{id}/` | GET | JSON: sensor data for patient |

## 🔄 Component Communication

```
ESP32 ──────── HTTPS ────────> Firebase Firestore
Flutter App ── Firebase SDK ──> Firebase Auth + Firestore
Django ─────── Firebase Admin ──> Firestore (read/write)
Flutter App ── FCM ──────────> Push Notifications
```

## 📊 ML Model Architecture

```
Input Layer          Hidden Layer          Output Layer
[Temperature] ─┐
                ├──> Scale (StandardScaler)
[Moisture] ────┼──> Scale ──> Linear Combination ──> Sigmoid ──> [Probability]
                │              (features × weights + bias)
[pH] ──────────┘

Weights:
  w_temp = 1.619
  w_moist = 2.522
  w_pH = 0.000
  bias = 0.060

Threshold: 0.5
  Probability >= 0.5 → Positive (Infected)
  Probability < 0.5 → Negative (Normal)
```

*Architecture Document v1.0 - Smart Bandage Project*
