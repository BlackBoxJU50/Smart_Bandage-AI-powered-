# Firebase Setup Guide - Smart Bandage

## Overview
This guide walks through setting up Firebase for the Smart Bandage project.  
Firebase provides Authentication, Cloud Firestore (database), and Cloud Messaging (push notifications).

---

## 1. Firebase Project Setup

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Click **Add project**
3. Enter project name: `smart-bandage` (or your preferred name)
4. Disable Google Analytics (optional)
5. Click **Create project**

> **Note:** The current config points to project `jucsesports-33de7`.  
> Update credentials in `firebase_config.h` and `flutter_app/` if using a different project.

---

## 2. Enable Authentication

1. In Firebase Console, go to **Authentication** → **Sign-in method**
2. Enable **Email/Password** sign-in
3. Click **Save**

### Create Default Users

#### ESP32 Device Account
```bash
Email: esp32@smartbandage.com
Password: SmartBandage123
```

#### Test Doctor Account
```bash
Email: doctor@smartbandage.com
Password: Doctor123
```

#### Test Guardian Account
```bash
Email: guardian@smartbandage.com
Password: Guardian123
```

---

## 3. Cloud Firestore Setup

1. Go to **Firestore Database** → **Create database**
2. Choose **Start in test mode** (for development)
3. Select a location nearest to you
4. Click **Enable**

### Deploy Security Rules

Replace the default rules with the contents of `firestore.rules`:

1. Go to **Firestore** → **Rules** tab
2. Paste the rules from `firestore.rules`
3. Click **Publish**

### Firestore Database Structure

```
firestore/
├── users/                          # User profiles
│   ├── {uid}/
│   │   ├── name: "string"
│   │   ├── email: "string"
│   │   ├── role: "guardian" | "doctor"
│   │   ├── phone: "string" (optional)
│   │   └── created_at: timestamp
│   
├── patients/                       # Patient records
│   ├── {patient_id}/
│   │   ├── name: "string"
│   │   ├── age: number
│   │   ├── guardian_id: "uid"
│   │   ├── doctor_id: "uid" (assigned by doctor)
│   │   ├── condition: "string"
│   │   ├── notes: "string" (optional)
│   │   └── created_at: timestamp
│   
├── sensor_data/                    # ESP32 sensor readings
│   ├── {reading_id}/
│   │   ├── patient_id: "string"
│   │   ├── temperature: number
│   │   ├── moisture: number
│   │   ├── ph: number
│   │   ├── prediction: 0 | 1
│   │   ├── probability: number
│   │   └── timestamp: timestamp
│   
└── doctor_comments/               # Doctor notes on patients
    ├── {comment_id}/
        ├── patient_id: "string"
        ├── doctor_id: "uid"
        ├── doctor_name: "string"
        ├── comment: "string"
        ├── medicine: "string" (optional prescription)
        ├── notes: "string" (optional)
        └── timestamp: timestamp
```

---

## 4. Firebase Cloud Messaging (FCM)

For push notifications when infection is detected:

1. Go to **Cloud Messaging** → **Send first message**
2. Note the **Server key** (used for sending notifications)

### Flutter Setup

Add to `flutter_app/android/app/build.gradle.kts`:
```kotlin
dependencies {
    // ... existing dependencies
    implementation(platform("com.google.firebase:firebase-bom:32.7.0"))
    implementation("com.google.firebase:firebase-messaging")
}
```

### iOS Setup
1. Upload APNs authentication key in Cloud Messaging settings
2. Enable Push Notifications capability in Xcode

---

## 5. Web App (Firebase for Django)

For Django Firebase Admin SDK:

### Service Account

1. Go to **Project Settings** → **Service accounts**
2. Click **Generate new private key**
3. Save as `firebase-service-account.json` in `django_server/`

### Environment Variables

```bash
FIREBASE_SERVICE_ACCOUNT_PATH=/path/to/firebase-service-account.json
FIREBASE_DATABASE_URL=https://jucsesports-33de7.firebaseio.com
```

---

## 6. Flutter Firebase Configuration

### Android

1. Register Android app in Firebase Console: `com.smartbandage.app`
2. Download `google-services.json`
3. Place it in `flutter_app/android/app/`

### iOS

1. Register iOS app in Firebase Console: `com.smartbandage.app`
2. Download `GoogleService-Info.plist`
3. Place in `flutter_app/ios/Runner/`

---

## 7. Verify Setup

### Test Firestore Write (ESP32)
```cpp
// After setup, the ESP32 should write data like:
FirebaseJson json;
json.set("fields/temperature/doubleValue", "37.5");
json.set("fields/moisture/doubleValue", "65");
json.set("fields/ph/doubleValue", "7.0");
json.set("fields/prediction/integerValue", "1");
json.set("fields/probability/doubleValue", "0.83");
```

### Test Firestore Read (Flutter)
```dart
// In Flutter, a guardian should see:
FirebaseFirestore.instance
    .collection('sensor_data')
    .where('patient_id', isEqualTo: 'PATIENT_001')
    .orderBy('timestamp', descending: true)
    .snapshots();
```

---

## 8. Troubleshooting

| Issue | Solution |
|-------|----------|
| ESP32 can't connect | Check WiFi credentials, Firebase project settings |
| Permission denied | Update Firestore rules for development: `allow read, write: if true;` |
| Flutter build fails | Run `flutter clean` then `flutter pub get` |
| Authentication fails | Verify user exists in Firebase Authentication |
| Comments not appearing | Check doctor_comments collection rules |
| Push notifications not working | Verify FCM token registration in Flutter |

---

## 9. Production Checklist

- [ ] Enable Firebase App Check
- [ ] Set up Firestore indexes for complex queries
- [ ] Configure Firestore backups
- [ ] Set up monitoring and alerts
- [ ] Review and harden security rules
- [ ] Enable rate limiting on Authentication
- [ ] Set up separate production and development projects

