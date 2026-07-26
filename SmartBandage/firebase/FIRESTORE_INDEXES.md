# Firestore Composite Index Requirements

The Flutter app and Django dashboard query sensor data using:
```
where('patient_id', isEqualTo: 'PATIENT_001').orderBy('timestamp', descending: true)
```

This query requires a **composite index** in Firestore. Without it, the query will fail and no data will appear.

## How to Create the Index

### Option 1: Firebase Console (Recommended)

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Select your project: `jucsesports-33de7`
3. Navigate to **Firestore Database** → **Indexes** tab
4. Click **Add Index**
5. Configure:
   - **Collection**: `sensor_data`
   - **Fields**:
     - `patient_id` → **Ascending**
     - `timestamp` → **Descending**
   - Click **Create**

### Option 2: Via Error Link

When the query runs and fails due to missing index, Firestore will log an error in the browser console (for web) or device logs (for mobile) with a direct link to create the index. Click that link to auto-configure.

### Option 3: CLI (firebase-tools)

```bash
firebase deploy --only firestore:indexes
```

With a `firestore.indexes.json` file:
```json
{
  "indexes": [
    {
      "collectionGroup": "sensor_data",
      "queryScope": "COLLECTION",
      "fields": [
        { "fieldPath": "patient_id", "order": "ASCENDING" },
        { "fieldPath": "timestamp", "order": "DESCENDING" }
      ]
    }
  ]
}
```

## Additional Indexes

The following queries also require indexes:

| Collection | Fields | Used By |
|-----------|--------|---------|
| `doctor_comments` | `patient_id` (ASC), `timestamp` (DESC) | Flutter Dashboard (doctor comments section) |

Create this as well if doctor comments aren't loading.

