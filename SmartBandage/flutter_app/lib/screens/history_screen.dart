import 'package:flutter/material.dart';
import 'package:cloud_firestore/cloud_firestore.dart';
import '../services/firebase_service.dart';

class HistoryScreen extends StatelessWidget {
  final String patientId;

  const HistoryScreen({super.key, required this.patientId});

  @override
  Widget build(BuildContext context) {
    if (patientId.isEmpty) {
      return const Scaffold(
        body: Center(child: Text('No patient ID available')),
      );
    }

    final firebaseService = FirebaseService();

    return Scaffold(
      appBar: AppBar(title: const Text('Reading History')),
      body: StreamBuilder<QuerySnapshot>(
        stream: firebaseService.getSensorDataStream(patientId),
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          }

          if (snapshot.hasError) {
            return Center(
              child: Text(
                'Error: ${snapshot.error}',
                style: const TextStyle(color: Colors.red),
              ),
            );
          }

          final docs = snapshot.data?.docs ?? [];
          if (docs.isEmpty) {
            return const Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(Icons.history, size: 64, color: Colors.grey),
                  SizedBox(height: 16),
                  Text(
                    'No history available',
                    style: TextStyle(fontSize: 18, color: Colors.grey),
                  ),
                ],
              ),
            );
          }

          return ListView.builder(
            padding: const EdgeInsets.all(12),
            itemCount: docs.length,
            itemBuilder: (context, index) {
              final data = docs[index].data() as Map<String, dynamic>;
              final temp = _getDouble(data, 'temperature');
              final moisture = _getDouble(data, 'moisture');
              final ph = _getDouble(data, 'ph');
              final prediction = _getDouble(data, 'prediction');
              final probability = _getDouble(data, 'probability');
              final timestamp = data['timestamp'] ?? '';

              final isInfected = prediction == 1;
              final timeStr = timestamp is Timestamp
                  ? '${timestamp.toDate().hour.toString().padLeft(2, '0')}:${timestamp.toDate().minute.toString().padLeft(2, '0')} ${timestamp.toDate().day}/${timestamp.toDate().month}'
                  : timestamp.toString();

              return Card(
                margin: const EdgeInsets.only(bottom: 8),
                child: ListTile(
                  leading: Container(
                    padding: const EdgeInsets.all(8),
                    decoration: BoxDecoration(
                      color: isInfected
                          ? Colors.red.shade50
                          : Colors.green.shade50,
                      shape: BoxShape.circle,
                    ),
                    child: Icon(
                      isInfected ? Icons.warning : Icons.check_circle,
                      color: isInfected ? Colors.red : Colors.green,
                    ),
                  ),
                  title: Text(
                    'Temp: ${temp.toStringAsFixed(1)}°C | Moist: ${moisture.toStringAsFixed(0)}%',
                    style: const TextStyle(fontSize: 14),
                  ),
                  subtitle: Text(
                    'pH: ${ph.toStringAsFixed(1)} | Prob: ${(probability * 100).toStringAsFixed(1)}% | $timeStr',
                    style: TextStyle(color: Colors.grey.shade600, fontSize: 12),
                  ),
                  trailing: Container(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 8,
                      vertical: 4,
                    ),
                    decoration: BoxDecoration(
                      color: isInfected
                          ? Colors.red.shade50
                          : Colors.green.shade50,
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Text(
                      isInfected ? 'POSITIVE' : 'NEGATIVE',
                      style: TextStyle(
                        color: isInfected ? Colors.red : Colors.green,
                        fontWeight: FontWeight.bold,
                        fontSize: 11,
                      ),
                    ),
                  ),
                ),
              );
            },
          );
        },
      ),
    );
  }

  double _getDouble(Map<String, dynamic> data, String field) {
    // Check common Firestore field formats
    if (data.containsKey(field)) {
      final val = data[field];
      if (val is double) return val;
      if (val is int) return val.toDouble();
      if (val is String) return double.tryParse(val) ?? 0.0;
      return 0.0;
    }
    // Check for nested Firestore format: fields.{field}.{type}
    if (data['fields'] != null) {
      final fields = data['fields'] as Map<String, dynamic>;
      if (fields[field] != null) {
        final fieldData = fields[field] as Map<String, dynamic>;
        final val = fieldData.values.first;
        if (val is double) return val;
        if (val is int) return val.toDouble();
        if (val is String) return double.tryParse(val) ?? 0.0;
      }
    }
    return 0.0;
  }
}
