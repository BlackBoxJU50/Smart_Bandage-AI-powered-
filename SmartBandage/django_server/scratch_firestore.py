import os
import django
import sys

# Set settings
sys.path.append('/Users/khanisking/IoT_project/SmartBandage/django_server')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'smart_bandage_django.settings')
django.setup()

from dashboard.views import get_firestore_client

db = get_firestore_client()
if not db:
    print("Failed to get firestore client!")
    sys.exit(1)

print("Firestore client initialized successfully!")

print("\n--- Patients Collection ---")
try:
    patients = db.collection('patients').stream()
    count = 0
    for doc in patients:
        count += 1
        print(f"Doc ID: {doc.id} => {doc.to_dict()}")
    print(f"Total patients found: {count}")
except Exception as e:
    print(f"Error reading patients: {e}")

print("\n--- Sensor Data Collection ---")
try:
    sensor_data = db.collection('sensor_data').limit(5).stream()
    count = 0
    for doc in sensor_data:
        count += 1
        print(f"Doc ID: {doc.id} => {doc.to_dict()}")
    print(f"Printed up to 5 sensor data documents.")
except Exception as e:
    print(f"Error reading sensor data: {e}")
