# Smart Bandage Project - Implementation Checklist

## Current Status: Flutter app running on Pixel 9 emulator
## ESP32 firmware uploaded with your WiFi/Firebase credentials

## Phase A: ML - Standalone Scripts ✅
- [x] Create evaluate.py - standalone evaluation metrics & visualizations
- [x] Create export_weights.py - standalone export for Arduino

## Phase B: Firebase Setup ✅
- [x] Create firestore.rules
- [x] Create Firebase setup guide (FIREBASE_SETUP_GUIDE.md)

## Phase C: ESP32 Firmware ✅
- [x] Update platformio.ini (correct Firebase library: Firebase Arduino Client Library for ESP8266 and ESP32)
- [x] Update main.cpp (Firebase_ESP_Client.h, WiFi: HARM 712, Firebase user: ahmedhasib2224@gmail.com)
- [x] ✅ BUILD + UPLOAD SUCCESSFUL (RAM: 14.8%, Flash: 81.0%)

## Phase D: Flutter App - Full Build
- [ ] Add Firebase dependencies to pubspec.yaml
- [ ] Create Firebase service layer (firebase_service.dart)
- [ ] Build Login screen
- [ ] Build Signup screen
- [ ] Build Dashboard screen
- [ ] Build History screen
- [ ] Build Profile screen
- [ ] Build main.dart with routing

## Phase E: Django Doctor Dashboard
- [ ] Set up Django project structure
- [ ] Create Django models
- [ ] Doctor authentication (Firebase)
- [ ] Dashboard with all patients
- [ ] Patient detail view with graphs
- [ ] Doctor comment system
- [ ] Search and filter
- [ ] Export reports

## Phase F: Documentation
- [ ] Create README.md
- [ ] Create architecture diagram (text-based)
- [ ] Create setup guide

## Phase G: Final Updates
- [x] Update TODO.md mark completion
- [x] Final integration check

## Phase H: Sensor Data Upload Fix (2026-07-25)
- [x] Created missing SmartBandage/firmware/platformio.ini (PlatformIO config with Firebase libs)
- [x] Created missing SmartBandage/firmware/src/main.cpp (Full ESP32 firmware with WiFi: Rafio)
- [x] Added NTP time synchronization for valid Firestore timestamps
- [x] Added upload retry mechanism (3 retries, 10s interval)
- [x] Fixed firebase_config.h credentials to match firmware (ahmedhasib2224@gmail.com)
- [x] Fixed history_screen.dart _getDouble() to handle nested Firestore document format
- [x] Created FIRESTORE_INDEXES.md - composite index setup guide
- [ ] ⚠️ **CRITICAL**: Create composite index in Firebase Console:
      1. Go to Firebase Console → Firestore → Indexes
      2. Add index: Collection `sensor_data`, Fields: `patient_id` ASC, `timestamp` DESC
- [ ] ⚠️ **CRITICAL**: Verify `ahmedhasib2224@gmail.com` user exists in Firebase Authentication
- [ ] ⚠️ **CRITICAL**: Upload firmware to ESP32 via PlatformIO
