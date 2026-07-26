import json
from datetime import datetime, timedelta, timezone
from django.shortcuts import render, redirect
from django.http import JsonResponse, HttpResponse
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt

# In-memory patient store (replace with Firebase Firestore in production)
PATIENTS_DB = {
    'PATIENT_001': {
        'patient_id': 'PATIENT_001',
        'name': 'John Doe',
        'age': 45,
        'guardian_name': 'Jane Doe',
        'guardian_email': 'guardian@example.com',
        'condition': 'Post-surgical wound on left leg',
        'doctor_notes': []
    }
}

SENSOR_DATA_DB = []  # Will be populated from Firebase

# ============================================================
# Firebase Integration Helper
# ============================================================
try:
    import firebase_admin
    from firebase_admin import credentials, firestore
    FIREBASE_AVAILABLE = True
except ImportError:
    FIREBASE_AVAILABLE = False
    print("[WARN] Firebase Admin SDK not installed. Using in-memory storage.")

def get_firestore_client():
    """Get or initialize Firebase Firestore client."""
    if not FIREBASE_AVAILABLE:
        return None
    try:
        if not firebase_admin._apps:
            from django.conf import settings
            import os
            service_account_path = os.path.join(settings.BASE_DIR, 'firebase-service-account.json')
            if os.path.exists(service_account_path):
                cred = credentials.Certificate(service_account_path)
                print(f"[FIREBASE] Initializing with service account certificate: {service_account_path}")
            else:
                # Fallback to application default credentials or env var
                env_path = os.environ.get('FIREBASE_SERVICE_ACCOUNT_PATH')
                if env_path and os.path.exists(env_path):
                    cred = credentials.Certificate(env_path)
                    print(f"[FIREBASE] Initializing with ENV service account: {env_path}")
                else:
                    cred = credentials.ApplicationDefault()
                    print("[FIREBASE] Initializing with ApplicationDefault credentials")
            
            firebase_admin.initialize_app(cred, {
                'projectId': 'jucsesports-33de7',
            })
        return firestore.client()
    except Exception as e:
        print(f"[FIREBASE] Init error: {e}")
        return None

def cleanup_old_sensor_data(db):
    """Delete positive prediction (infected, pred == 1) data older than 10 minutes from Firestore."""
    try:
        # Calculate time threshold: 10 minutes ago
        time_threshold = datetime.now(timezone.utc) - timedelta(minutes=10)
        # Convert to ISO 8601 string format (e.g. YYYY-MM-DDTHH:MM:SSZ)
        time_threshold_str = time_threshold.strftime("%Y-%m-%dT%H:%M:%SZ")

        # Query all docs in sensor_data where prediction is 1 (infected)
        # Note: We keep the healthy (prediction == 0 / negative) ones permanently
        docs = db.collection('sensor_data') \
            .where('prediction', '==', 1) \
            .stream()

        count = 0
        for doc in docs:
            data = doc.to_dict()
            doc_timestamp = data.get('timestamp')
            # If document timestamp is older than 10 minutes, delete it
            if doc_timestamp and doc_timestamp < time_threshold_str:
                db.collection('sensor_data').document(doc.id).delete()
                count += 1

        if count > 0:
            print(f"[FIREBASE CLEANUP] Successfully deleted {count} warning/infected records older than 10 minutes.")
    except Exception as e:
        print(f"[FIREBASE CLEANUP] Error during cleanup: {e}")

def fetch_sensor_data_from_firebase(patient_id='PATIENT_001'):
    """Fetch latest sensor readings from Firebase."""
    db = get_firestore_client()
    if db:
        try:
            # Run cleanup to remove positive prediction data older than 10 minutes
            cleanup_old_sensor_data(db)

            docs = db.collection('sensor_data') \
                .where('patient_id', '==', patient_id) \
                .order_by('timestamp', direction=firestore.Query.DESCENDING) \
                .limit(100) \
                .stream()
            
            results = []
            for doc in docs:
                data = doc.to_dict()
                # Safely convert DatetimeWithNanoseconds to string
                if 'timestamp' in data and hasattr(data['timestamp'], 'isoformat'):
                    data['timestamp'] = data['timestamp'].isoformat()
                results.append(data)
            return results
        except Exception as e:
            print(f"[FIREBASE] Fetch error: {e}")
    return SENSOR_DATA_DB

def fetch_doctor_comments(patient_id='PATIENT_001'):
    """Fetch doctor comments from Firebase."""
    db = get_firestore_client()
    if db:
        try:
            docs = db.collection('doctor_comments') \
                .where('patient_id', '==', patient_id) \
                .order_by('timestamp', direction=firestore.Query.DESCENDING) \
                .limit(20) \
                .stream()
            
            results = []
            for doc in docs:
                data = doc.to_dict()
                if 'timestamp' in data and hasattr(data['timestamp'], 'isoformat'):
                    data['timestamp'] = data['timestamp'].isoformat()
                results.append(data)
            return results
        except Exception as e:
            print(f"[FIREBASE] Fetch comments error: {e}")
    return PATIENTS_DB.get(patient_id, {}).get('doctor_notes', [])

def fetch_patients_from_firebase():
    """Fetch all patients from Firestore, or fallback to PATIENTS_DB."""
    db = get_firestore_client()
    if db:
        try:
            docs = db.collection('patients').stream()
            patients_dict = {}
            for doc in docs:
                data = doc.to_dict()
                pid = data.get('patient_id')
                if pid:
                    patients_dict[pid] = {
                        'patient_id': pid,
                        'name': data.get('name', 'Unknown'),
                        'age': data.get('age', 30),
                        'guardian_name': data.get('guardian_name', data.get('name', 'N/A')),
                        'guardian_email': data.get('guardian_email', 'N/A'),
                        'condition': data.get('condition', 'Wound monitoring'),
                        'doctor_notes': []
                    }
            if patients_dict:
                return patients_dict
        except Exception as e:
            print(f"[FIREBASE] Fetch patients error: {e}")
    return PATIENTS_DB

# ============================================================
# Views
# ============================================================

def login_view(request):
    """Doctor login page."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'dashboard/login.html', {
                'error': 'Invalid email or password'
            })

    return render(request, 'dashboard/login.html')


def logout_view(request):
    """Logout doctor."""
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    """Main doctor dashboard showing all patients."""
    patients = []
    patients_db = fetch_patients_from_firebase()
    for pid, data in patients_db.items():
        sensor_data = fetch_sensor_data_from_firebase(pid)
        latest = sensor_data[0] if sensor_data else None

        status = 'No Data'
        status_color = 'secondary'

        if latest:
            prediction = latest.get('prediction', 0)
            prob = latest.get('probability', 0)
            if prediction == 1:
                status = 'Warning' if prob < 0.8 else 'Critical'
                status_color = 'warning' if prob < 0.8 else 'danger'
            else:
                status = 'Healthy'
                status_color = 'success'

        patients.append({
            'patient_id': pid,
            'name': data.get('name', 'Unknown'),
            'guardian_name': data.get('guardian_name', 'N/A'),
            'condition': data.get('condition', 'N/A'),
            'status': status,
            'status_color': status_color,
            'temperature': latest.get('temperature', '--') if latest else '--',
            'moisture': latest.get('moisture', '--') if latest else '--',
            'ph': latest.get('ph', '--') if latest else '--',
            'probability': latest.get('probability', '--') if latest else '--',
            'last_updated': latest.get('timestamp', 'Never') if latest else 'Never',
        })

    # Search and filter
    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')

    if search_query:
        patients = [p for p in patients
                    if search_query.lower() in p['name'].lower()
                    or search_query.upper() in p['patient_id']]

    if status_filter:
        patients = [p for p in patients if p['status'].lower() == status_filter.lower()]

    context = {
        'patients': patients,
        'search_query': search_query,
        'status_filter': status_filter,
        'total_patients': len(patients),
        'healthy_count': sum(1 for p in patients if p['status'] == 'Healthy'),
        'warning_count': sum(1 for p in patients if p['status'] == 'Warning'),
        'critical_count': sum(1 for p in patients if p['status'] == 'Critical'),
    }
    return render(request, 'dashboard/dashboard.html', context)


@login_required
def patient_detail(request, patient_id):
    """Detailed view for a single patient."""
    patients_db = fetch_patients_from_firebase()
    patient = patients_db.get(patient_id)
    if not patient:
        return render(request, 'dashboard/404.html', {'patient_id': patient_id}, status=404)

    sensor_data_list = fetch_sensor_data_from_firebase(patient_id)
    doctor_comments = fetch_doctor_comments(patient_id)
    latest = sensor_data_list[0] if sensor_data_list else None

    import json
    sensor_data_json = json.dumps(sensor_data_list)

    return render(request, 'dashboard/patient_detail.html', {
        'patient': patient,
        'latest': latest,
        'sensor_data_list': sensor_data_list,
        'sensor_data_json': sensor_data_json,
        'doctor_comments': doctor_comments,
    })


@csrf_exempt
@login_required
def add_comment(request, patient_id):
    """Add a doctor comment for a patient."""
    if request.method == 'POST':
        comment_text = request.POST.get('comment', '')
        medicine = request.POST.get('medicine', '')

        comment_data = {
            'patient_id': patient_id,
            'doctor_id': str(request.user.id),
            'doctor_name': request.user.get_full_name() or request.user.username,
            'comment': comment_text,
            'medicine': medicine,
            'timestamp': datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

        # Store in Firebase if available
        db = get_firestore_client()
        if db:
            try:
                db.collection('doctor_comments').add(comment_data)
            except Exception as e:
                print(f"[FIREBASE] Add comment error: {e}")

        # Also store in local DB
        if patient_id in PATIENTS_DB:
            PATIENTS_DB[patient_id]['doctor_notes'].append(comment_data)

        return redirect('patient_detail', patient_id=patient_id)

    return redirect('dashboard')


@login_required
def export_report(request, patient_id):
    """Export patient report as text file."""
    patient = PATIENTS_DB.get(patient_id, {})
    sensor_data = fetch_sensor_data_from_firebase(patient_id)
    comments = fetch_doctor_comments(patient_id)

    report_lines = [
        "=" * 60,
        "SMART BANDAGE - PATIENT REPORT",
        "=" * 60,
        f"Patient ID: {patient_id}",
        f"Patient Name: {patient.get('name', 'Unknown')}",
        f"Condition: {patient.get('condition', 'N/A')}",
        f"Guardian: {patient.get('guardian_name', 'N/A')}",
        "",
        "-" * 60,
        "LATEST READING",
        "-" * 60,
    ]

    if sensor_data:
        latest = sensor_data[0]
        report_lines.extend([
            f"Temperature: {latest.get('temperature', '--')}°C",
            f"Moisture: {latest.get('moisture', '--')}%",
            f"pH: {latest.get('ph', '--')}",
            f"Prediction: {'POSITIVE (Infected)' if latest.get('prediction') == 1 else 'NEGATIVE (Normal)'}",
            f"Probability: {latest.get('probability', '--')}",
        ])
    else:
        report_lines.append("No sensor data available")

    report_lines.extend([
        "",
        "-" * 60,
        "DOCTOR COMMENTS",
        "-" * 60,
    ])

    for c in comments:
        report_lines.extend([
            f"Dr. {c.get('doctor_name', 'Unknown')}:",
            f"  Comment: {c.get('comment', '')}",
            f"  Medicine: {c.get('medicine', 'N/A')}",
            f"  Time: {c.get('timestamp', 'N/A')}",
            "",
        ])

    report_content = "\n".join(report_lines)
    response = HttpResponse(report_content, content_type='text/plain')
    response['Content-Disposition'] = f'attachment; filename="patient_{patient_id}_report.txt"'
    return response


# ============================================================
# API Views (JSON)
# ============================================================

@login_required
def api_patients(request):
    """API endpoint returning all patients and latest data."""
    patients_data = []
    for pid, data in PATIENTS_DB.items():
        sensor_data = fetch_sensor_data_from_firebase(pid)
        latest = sensor_data[0] if sensor_data else None
        patients_data.append({
            'patient_id': pid,
            'name': data.get('name'),
            'condition': data.get('condition'),
            'latest_reading': latest,
        })
    return JsonResponse({'patients': patients_data})


@login_required
def api_sensor_data(request, patient_id):
    """API endpoint returning sensor data for a specific patient."""
    sensor_data = fetch_sensor_data_from_firebase(patient_id)
    return JsonResponse({'sensor_data': sensor_data})
