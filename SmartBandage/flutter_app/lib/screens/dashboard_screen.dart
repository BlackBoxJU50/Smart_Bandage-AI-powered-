import 'package:flutter/material.dart';
import '../services/firebase_service.dart';
import 'history_screen.dart';
import 'profile_screen.dart';
import 'login_screen.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';

class DashboardScreen extends StatefulWidget {
  const DashboardScreen({super.key});

  @override
  State<DashboardScreen> createState() => _DashboardScreenState();
}

class _DashboardScreenState extends State<DashboardScreen> {
  final _firebaseService = FirebaseService();
  User? _user;
  Map<String, dynamic>? _userProfile;
  String _patientId = '';
  int _selectedIndex = 0;
  bool _isLoading = true;
  String? _errorMessage;

  @override
  void initState() {
    super.initState();
    _user = _firebaseService.getCurrentUser();
    if (_user == null) {
      _errorMessage = 'Not logged in';
      _isLoading = false;
    } else {
      _loadUserProfile();
    }
  }

  Future<void> _loadUserProfile() async {
    setState(() {
      _isLoading = true;
      _errorMessage = null;
    });

    try {
      final profile = await _firebaseService
          .getUserProfile(_user!.uid)
          .timeout(const Duration(seconds: 10));

      if (mounted) {
        setState(() {
          _isLoading = false;
          if (profile != null) {
            _userProfile = profile;
            _patientId = profile['patient_id'] ?? '';
            if (_patientId.isEmpty) {
              _errorMessage =
                  'Your account has no patient assigned.\nPlease sign up with a Patient ID or contact your doctor.';
            }
          } else {
            _errorMessage =
                'User profile not found in database.\nPlease sign up first to create your profile.\n\n'
                'If you already signed up, check your Firebase Firestore has a "users/{uid}" document.';
          }
        });
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _isLoading = false;
          _errorMessage =
              'Could not load profile: $e\n\n'
              'Make sure Firebase Authentication and Firestore are properly configured.';
        });
      }
    }
  }

  Future<void> _logout() async {
    await _firebaseService.logout();
    if (mounted) {
      Navigator.pushAndRemoveUntil(
        context,
        MaterialPageRoute(builder: (_) => const LoginScreen()),
        (route) => false,
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    // Show loading spinner while fetching profile
    if (_isLoading) {
      return Scaffold(
        appBar: AppBar(
          title: const Text('Smart Bandage'),
          automaticallyImplyLeading: false,
        ),
        body: const Center(child: CircularProgressIndicator()),
      );
    }

    // Show error message if profile load failed
    if (_errorMessage != null) {
      return Scaffold(
        appBar: AppBar(
          title: const Text('Smart Bandage'),
          automaticallyImplyLeading: false,
          actions: [
            IconButton(icon: const Icon(Icons.logout), onPressed: _logout),
          ],
        ),
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Icon(
                  Icons.error_outline,
                  size: 72,
                  color: Colors.orange.shade400,
                ),
                const SizedBox(height: 20),
                Text(
                  'Account Setup Needed',
                  style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                  ),
                ),
                const SizedBox(height: 12),
                Text(
                  _errorMessage!,
                  textAlign: TextAlign.center,
                  style: TextStyle(
                    fontSize: 15,
                    color: Colors.grey.shade700,
                    height: 1.5,
                  ),
                ),
                const SizedBox(height: 32),
                ElevatedButton.icon(
                  onPressed: _loadUserProfile,
                  icon: const Icon(Icons.refresh),
                  label: const Text('Retry'),
                  style: ElevatedButton.styleFrom(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 32,
                      vertical: 14,
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                OutlinedButton.icon(
                  onPressed: _logout,
                  icon: const Icon(Icons.logout),
                  label: const Text('Logout'),
                  style: OutlinedButton.styleFrom(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 32,
                      vertical: 14,
                    ),
                  ),
                ),
              ],
            ),
          ),
        ),
      );
    }

    // Normal dashboard with bottom nav
    final screens = [
      _buildDashboard(),
      HistoryScreen(patientId: _patientId),
      ProfileScreen(user: _user, userProfile: _userProfile),
    ];

    return Scaffold(
      body: screens[_selectedIndex],
      bottomNavigationBar: NavigationBar(
        selectedIndex: _selectedIndex,
        onDestinationSelected: (i) => setState(() => _selectedIndex = i),
        destinations: const [
          NavigationDestination(
            icon: Icon(Icons.dashboard),
            label: 'Dashboard',
          ),
          NavigationDestination(icon: Icon(Icons.history), label: 'History'),
          NavigationDestination(icon: Icon(Icons.person), label: 'Profile'),
        ],
      ),
    );
  }

  // --- Dashboard Content ---

  Widget _buildDashboard() {
    return SafeArea(
      child: RefreshIndicator(
        onRefresh: _loadUserProfile,
        child: SingleChildScrollView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Patient Dashboard',
                style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                  fontWeight: FontWeight.bold,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                'Patient ID: $_patientId',
                style: TextStyle(color: Colors.grey.shade600),
              ),
              const SizedBox(height: 20),
              StreamBuilder<QuerySnapshot>(
                stream: _firebaseService.getSensorDataStream(_patientId),
                builder: (context, snapshot) {
                  if (snapshot.connectionState == ConnectionState.waiting) {
                    return const Center(child: CircularProgressIndicator());
                  }
                  if (snapshot.hasError) {
                    return Card(
                      color: Colors.red.shade50,
                      child: Padding(
                        padding: const EdgeInsets.all(16),
                        child: Text(
                          'Error loading sensor data: ${snapshot.error}',
                          style: const TextStyle(color: Colors.red),
                        ),
                      ),
                    );
                  }
                  final docs = snapshot.data?.docs ?? [];
                  if (docs.isEmpty) {
                    return Card(
                      child: Padding(
                        padding: const EdgeInsets.all(32),
                        child: Column(
                          children: [
                            Icon(
                              Icons.sensors_off,
                              size: 48,
                              color: Colors.grey.shade400,
                            ),
                            const SizedBox(height: 16),
                            Text(
                              'No sensor data yet',
                              style: TextStyle(
                                fontSize: 18,
                                color: Colors.grey.shade600,
                              ),
                            ),
                            const SizedBox(height: 8),
                            Text(
                              'Connect and power on the ESP32 device.\n'
                              'It will send readings every 15 seconds.',
                              textAlign: TextAlign.center,
                              style: TextStyle(color: Colors.grey.shade500),
                            ),
                          ],
                        ),
                      ),
                    );
                  }

                  final latestData = docs.first.data() as Map<String, dynamic>;
                  final temp = _getField(latestData, 'temperature');
                  final moisture = _getField(latestData, 'moisture');
                  final ph = _getField(latestData, 'ph');
                  final prediction = _getField(latestData, 'prediction');
                  final probability = _getField(latestData, 'probability');
                  final timestamp = _getField(latestData, 'timestamp');

                  final isInfected = prediction == 1 || prediction == '1';
                  final probValue = (probability is num)
                      ? probability.toDouble()
                      : 0.0;
                  final tempValue = (temp is num) ? temp.toDouble() : 0.0;
                  final moistValue = (moisture is num)
                      ? moisture.toDouble()
                      : 0.0;
                  final phValue = (ph is num) ? ph.toDouble() : 7.0;

                  return _buildSensorData(
                    tempValue,
                    moistValue,
                    phValue,
                    probValue,
                    isInfected,
                    timestamp,
                  );
                },
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildSensorData(
    double tempValue,
    double moistValue,
    double phValue,
    double probValue,
    bool isInfected,
    dynamic timestamp,
  ) {
    return Column(
      children: [
        // Status Card
        Card(
          color: isInfected ? Colors.red.shade50 : Colors.green.shade50,
          child: Padding(
            padding: const EdgeInsets.all(20),
            child: Row(
              children: [
                Container(
                  padding: const EdgeInsets.all(12),
                  decoration: BoxDecoration(
                    color: isInfected ? Colors.red : Colors.green,
                    shape: BoxShape.circle,
                  ),
                  child: Icon(
                    isInfected ? Icons.warning_amber : Icons.check_circle,
                    color: Colors.white,
                    size: 32,
                  ),
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        isInfected ? '⚠ Possible Infection' : '✓ Healthy',
                        style: TextStyle(
                          fontSize: 20,
                          fontWeight: FontWeight.bold,
                          color: isInfected
                              ? Colors.red.shade800
                              : Colors.green.shade800,
                        ),
                      ),
                      if (isInfected)
                        Text(
                          'Contact your doctor immediately',
                          style: TextStyle(color: Colors.red.shade700),
                        ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 16),

        // Sensor Cards Row 1
        Row(
          children: [
            Expanded(
              child: _buildSensorCard(
                'Temperature',
                '${tempValue.toStringAsFixed(1)}°C',
                Icons.thermostat,
                Colors.orange,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildSensorCard(
                'Moisture',
                '${moistValue.toStringAsFixed(0)}%',
                Icons.water_drop,
                Colors.blue,
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),

        // Sensor Cards Row 2
        Row(
          children: [
            Expanded(
              child: _buildSensorCard(
                'pH Level',
                phValue.toStringAsFixed(1),
                Icons.science,
                Colors.purple,
              ),
            ),
            const SizedBox(width: 12),
            Expanded(
              child: _buildSensorCard(
                'Probability',
                '${(probValue * 100).toStringAsFixed(1)}%',
                Icons.analytics,
                isInfected ? Colors.red : Colors.green,
              ),
            ),
          ],
        ),
        const SizedBox(height: 20),

        // Probability Bar
        Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  'Infection Probability',
                  style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
                ),
                const SizedBox(height: 12),
                ClipRRect(
                  borderRadius: BorderRadius.circular(8),
                  child: LinearProgressIndicator(
                    value: probValue,
                    minHeight: 12,
                    backgroundColor: Colors.grey.shade200,
                    valueColor: AlwaysStoppedAnimation<Color>(
                      probValue >= 0.5 ? Colors.red : Colors.green,
                    ),
                  ),
                ),
                const SizedBox(height: 8),
                Text(
                  '${(probValue * 100).toStringAsFixed(1)}% probability of infection',
                  style: TextStyle(color: Colors.grey.shade600),
                ),
              ],
            ),
          ),
        ),
        const SizedBox(height: 20),

        // Doctor Comments
        _buildDoctorComments(),
        const SizedBox(height: 20),

        // Last Sync
        Center(
          child: Text(
            'Last sync: ${timestamp?.toString() ?? 'N/A'}',
            style: TextStyle(color: Colors.grey.shade500, fontSize: 12),
          ),
        ),
      ],
    );
  }

  Widget _buildSensorCard(
    String label,
    String value,
    IconData icon,
    Color color,
  ) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Icon(icon, color: color, size: 28),
            const SizedBox(height: 8),
            Text(
              value,
              style: const TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
                color: Colors.black87,
              ),
            ),
            const SizedBox(height: 4),
            Text(
              label,
              style: TextStyle(color: Colors.grey.shade600, fontSize: 12),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildDoctorComments() {
    return StreamBuilder<QuerySnapshot>(
      stream: _firebaseService.getDoctorComments(_patientId),
      builder: (context, snapshot) {
        if (!snapshot.hasData || snapshot.data!.docs.isEmpty) {
          return const SizedBox.shrink();
        }
        final comments = snapshot.data!.docs.toList();
        comments.sort((a, b) {
          final aTime = (a.data() as Map<String, dynamic>)['timestamp'] as String? ?? '';
          final bTime = (b.data() as Map<String, dynamic>)['timestamp'] as String? ?? '';
          return bTime.compareTo(aTime);
        });
        return Card(
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                const Text(
                  "Doctor's Notes",
                  style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
                ),
                const SizedBox(height: 12),
                ...comments.map((doc) {
                  final data = doc.data() as Map<String, dynamic>;
                  return Padding(
                    padding: const EdgeInsets.only(bottom: 12),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Dr. ${data['doctor_name'] ?? 'Unknown'}',
                          style: const TextStyle(fontWeight: FontWeight.w500),
                        ),
                        const SizedBox(height: 4),
                        Text(data['comment'] ?? ''),
                        if (data['medicine'] != null) ...[
                          const SizedBox(height: 4),
                          Text(
                            'Medicine: ${data['medicine']}',
                            style: TextStyle(color: Colors.blue.shade700),
                          ),
                        ],
                      ],
                    ),
                  );
                }),
              ],
            ),
          ),
        );
      },
    );
  }

  dynamic _getField(Map<String, dynamic> data, String field) {
    // Check common Firestore field formats
    if (data.containsKey(field)) return data[field];
    // Check for nested Firestore format: fields.{field}.{type}
    if (data['fields'] != null) {
      final fields = data['fields'] as Map<String, dynamic>;
      if (fields[field] != null) {
        final fieldData = fields[field] as Map<String, dynamic>;
        return fieldData.values.first;
      }
    }
    return null;
  }
}
