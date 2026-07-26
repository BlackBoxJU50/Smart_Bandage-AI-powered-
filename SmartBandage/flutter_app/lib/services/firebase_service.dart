import 'package:firebase_auth/firebase_auth.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_messaging/firebase_messaging.dart';

class FirebaseService {
  final FirebaseAuth _auth = FirebaseAuth.instance;
  final FirebaseFirestore _firestore = FirebaseFirestore.instance;
  final FirebaseMessaging _messaging = FirebaseMessaging.instance;

  Future<User?> login(String email, String password) async {
    try {
      final result = await _auth.signInWithEmailAndPassword(email: email, password: password);
      return result.user;
    } on FirebaseAuthException catch (e) {
      throw Exception(_handleAuthError(e));
    }
  }

  Future<User?> signup({required String name, required String email, required String password, required String patientId}) async {
    try {
      final result = await _auth.createUserWithEmailAndPassword(email: email, password: password);
      final user = result.user;
      if (user != null) {
        await _firestore.collection('users').doc(user.uid).set({
          'name': name, 'email': email, 'role': 'guardian', 'patient_id': patientId,
          'created_at': FieldValue.serverTimestamp(),
        });
        await _firestore.collection('patients').doc(patientId).set({
          'patient_id': patientId, 'guardian_id': user.uid, 'name': name,
          'created_at': FieldValue.serverTimestamp(),
        });
      }
      return user;
    } on FirebaseAuthException catch (e) {
      throw Exception(_handleAuthError(e));
    }
  }

  Future<void> logout() async => await _auth.signOut();
  User? getCurrentUser() => _auth.currentUser;

  String _handleAuthError(FirebaseAuthException e) {
    switch (e.code) {
      case 'user-not-found': return 'No user found with this email';
      case 'wrong-password': return 'Wrong password';
      case 'email-already-in-use': return 'Email already registered';
      case 'weak-password': return 'Password should be at least 6 characters';
      case 'invalid-email': return 'Invalid email address';
      case 'invalid-credential': return 'Invalid email or password';
      default: return 'Authentication failed: ${e.message}';
    }
  }

  Future<void> cleanupOldSensorData() async {
    try {
      final timeThreshold = DateTime.now().toUtc().subtract(const Duration(minutes: 10));
      // Format to ISO 8601 YYYY-MM-DDTHH:MM:SSZ
      final timeThresholdStr = timeThreshold.toIso8601String().split('.').first + 'Z';

      final querySnapshot = await _firestore
          .collection('sensor_data')
          .where('prediction', isEqualTo: 1)
          .get();

      final batch = _firestore.batch();
      int count = 0;

      for (var doc in querySnapshot.docs) {
        final data = doc.data();
        final timestampStr = data['timestamp'] as String?;
        if (timestampStr != null && timestampStr.compareTo(timeThresholdStr) < 0) {
          batch.delete(doc.reference);
          count++;
        }
      }

      if (count > 0) {
        await batch.commit();
        print('[FIREBASE CLEANUP] Deleted $count warning records older than 10 mins.');
      }
    } catch (e) {
      print('[FIREBASE CLEANUP] Error: $e');
    }
  }

  Stream<QuerySnapshot> getSensorDataStream(String patientId) {
    cleanupOldSensorData();
    return _firestore.collection('sensor_data').where('patient_id', isEqualTo: patientId).orderBy('timestamp', descending: true).limit(50).snapshots();
  }

  Future<Map<String, dynamic>?> getLatestReading(String patientId) async {
    cleanupOldSensorData();
    final snapshot = await _firestore.collection('sensor_data').where('patient_id', isEqualTo: patientId).orderBy('timestamp', descending: true).limit(1).get();
    if (snapshot.docs.isNotEmpty) return snapshot.docs.first.data();
    return null;
  }

  Stream<QuerySnapshot> getDoctorComments(String patientId) {
    return _firestore.collection('doctor_comments').where('patient_id', isEqualTo: patientId).snapshots();
  }

  Future<Map<String, dynamic>?> getUserProfile(String uid) async {
    final doc = await _firestore.collection('users').doc(uid).get();
    return doc.data();
  }

  Future<void> updateUserProfile(String uid, Map<String, dynamic> data) async {
    await _firestore.collection('users').doc(uid).update(data);
  }

  Future<String?> getFCMToken() async {
    try { return await _messaging.getToken(); } catch (e) { return null; }
  }

  Future<void> subscribeToPatientAlerts(String patientId) async {
    await _messaging.subscribeToTopic('patient_$patientId');
  }

  Future<void> requestNotificationPermission() async {
    await _messaging.requestPermission(alert: true, badge: true, sound: true);
  }

  void configureForegroundNotifications() {
    FirebaseMessaging.onMessage.listen((RemoteMessage message) {});
    FirebaseMessaging.onMessageOpenedApp.listen((RemoteMessage message) {});
  }

  Future<Map<String, dynamic>?> getPatientDoctor(String patientId) async {
    final patientDoc = await _firestore.collection('patients').doc(patientId).get();
    if (patientDoc.exists) {
      final doctorId = patientDoc.data()?['doctor_id'];
      if (doctorId != null) {
        final doctorDoc = await _firestore.collection('users').doc(doctorId).get();
        return doctorDoc.data();
      }
    }
    return null;
  }
}
