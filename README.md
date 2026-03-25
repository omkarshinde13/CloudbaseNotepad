# Cloudbase Notepad

## Firebase Database Setup

This project uses Firebase for data storage:

1. The project already includes the necessary Firebase service account credentials:
   - File: `cloudbasenotepad-firebase-adminsdk-fbsvc-ed6adf97cf.json`

2. No additional database setup is needed - Firebase is cloud-based and automatically configured.

## Running the Application

1. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Run the application:
   ```
   python main.py
   ```

3. The application should now be running at: http://localhost:5000

## Firebase Database Usage

The application uses Firebase Firestore for storing:
- Users
- Notes
- Tags
- Templates

Firebase Storage is also available for file uploads.

## Data Migration

If you're migrating from a previous MySQL version of this application:

1. Run the migration script:
   ```
   python migrate_to_firebase.py
   ```

This will copy all your existing MySQL data to Firebase.

## Firebase Database Management

The Firebase database can be managed through the Firebase Console:
https://console.firebase.google.com/project/cloudbasenotepad/

You can:
- View and edit data directly in the Firestore Database section
- Manage users in the Authentication section
- View file uploads in the Storage section 