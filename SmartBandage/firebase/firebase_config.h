/*
 * Smart Bandage - Firebase Configuration
 * 
 * Firebase Project: jucsesports-33de7
 * Use these credentials for ESP32 firmware and Django backend
 */

#ifndef FIREBASE_CONFIG_H
#define FIREBASE_CONFIG_H

// Firebase Project Configuration
#define FIREBASE_PROJECT_ID "jucsesports-33de7"
#define FIREBASE_API_KEY "AIzaSyDTpm8LPsGdt21bDK_BCMLCA-P2wZ1bPvo"
#define FIREBASE_AUTH_DOMAIN "jucsesports-33de7.firebaseapp.com"
#define FIREBASE_DATABASE_URL "https://jucsesports-33de7.firebaseio.com"
#define FIREBASE_STORAGE_BUCKET "jucsesports-33de7.firebasestorage.app"
#define FIREBASE_MESSAGING_SENDER_ID "130255491444"
#define FIREBASE_APP_ID "1:130255491444:web:5216934db4766fe8aedc21"

// Firestore Collections
#define COLLECTION_USERS "users"
#define COLLECTION_PATIENTS "patients"
#define COLLECTION_SENSOR_DATA "sensor_data"
#define COLLECTION_DOCTOR_COMMENTS "doctor_comments"

// Authentication (for ESP32 device - create this user in Firebase Auth)
#define FIREBASE_DEVICE_EMAIL "ahmedhasib2224@gmail.com"
#define FIREBASE_DEVICE_PASSWORD "hasibhak@321432"

#endif // FIREBASE_CONFIG_H
