# LinkedIn Post - Smart Bandage Project

---

**Post Content:**

🚀 Excited to share my latest project: **Smart Bandage - AI-Powered Wound Infection Monitoring System** 🩹🤖

Every year, millions of bedridden and paralysed patients suffer from undetected wound infections that lead to severe complications. Traditional monitoring relies on periodic visual checks — often too late.

**I built a solution.**

🔧 **What is it?**
An IoT-based smart bandage that continuously monitors wound health using:
- 🌡️ **DS18B20 Temperature Sensor** — detects localised inflammation
- 💧 **Moisture Sensor** — measures wound exudate levels
- 🧠 **On-device ML Inference** — Logistic Regression running directly on ESP32

📊 **The Results:**
- ✅ **98.64% accuracy** in detecting wound infections
- ✅ Trained on **1,100 synthetic samples** (Temperature, Moisture, pH)
- ✅ **Precision: 98.13% | Recall: 99.06% | F1 Score: 98.59%**
- ✅ Only **2 false positives** and **1 false negative** out of 220 test samples

🏗️ **System Architecture:**
```
ESP32 Sensors → ML Inference → Firebase Cloud → Flutter App (Guardian) + Django Dashboard (Doctor)
```

📱 **Key Features:**
- Real-time monitoring every **15 seconds**
- Colour-coded infection alerts (Green = Healthy, Red = Infected)
- **Flutter mobile app** for guardians
- **Django web dashboard** for doctors with patient management
- Push notifications via **Firebase Cloud Messaging**
- Doctor comment & prescription system
- Total hardware cost: **~$25/unit** 💰

🧪 **Tech Stack:**
ESP32 (C++) | scikit-learn (Python) | Firebase (Auth + Firestore + FCM) | Flutter (Dart) | Django (Python)

📄 Full project report with methodology, literature review, and results available.

This project demonstrates how **IoT + Edge AI** can create affordable, accessible healthcare solutions for those who need them most.

#IoT #MachineLearning #Healthcare #ESP32 #Flutter #Django #Firebase #AI #MedTech #WoundCare #EdgeAI #DigitalHealth

---

**Suggested Image:** Attach the confusion matrix plot from `SmartBandage/ml/confusion_matrix.png` as the post image.

---

*Copy the content above and paste it directly into LinkedIn.*
