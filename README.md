# CloudbaseNotepad

CloudbaseNotepad is a cloud-based note-taking application built with **Python, Flask, Firebase Firestore, and Firebase Storage**.

It allows users to create, edit, organize, search, and manage notes while storing application data in Firebase.

---

## Features

* User registration and login
* Create and edit notes
* Delete notes
* Search notes
* Tags and note organization
* Note templates
* Shared notes
* File uploads
* Firebase Firestore database
* Firebase Storage
* Flask web application
* Environment-based Firebase configuration
* Automatic Windows setup using `setup_and_run.bat`

---

## Technology Stack

| Technology                 | Purpose                         |
| -------------------------- | ------------------------------- |
| Python                     | Backend programming language    |
| Flask                      | Web framework                   |
| Firebase Firestore         | Cloud database                  |
| Firebase Storage           | File storage                    |
| Firebase Admin SDK         | Server-side Firebase connection |
| HTML/CSS/JavaScript        | Frontend                        |
| Python Virtual Environment | Dependency isolation            |

---

# Project Structure

```text
CloudbaseNotepad/
│
├── app.py
├── main.py
├── routes.py
├── models.py
├── forms.py
│
├── firebase_db.py
├── firebase_db_helper.py
├── migrate_to_firebase.py
│
├── requirements.txt
├── setup_and_run.bat
├── .env
├── .gitignore
│
├── templates/
├── static/
│
├── firebase-service-account.json
│
└── .venv/
```

> The Firebase service-account JSON file and `.env` file should never be uploaded to a public Git repository.

---

# Requirements

Before running CloudbaseNotepad, you need:

* Windows
* Python 3.10 or newer
* Internet connection
* A Firebase account
* A Firebase project
* Firestore Database enabled
* Firebase Storage enabled
* Firebase Admin SDK service-account JSON

---

# Firebase Setup

## 1. Create a Firebase Project

Open the Firebase Console:

https://console.firebase.google.com/

Create a new Firebase project.

Example:

```text
Cloudbase Notepad
```

Firebase will generate a Project ID automatically.

---

## 2. Enable Firestore

In Firebase Console:

```text
Build
   ↓
Firestore Database
   ↓
Create database
```

Choose an appropriate database location.

For production applications, use appropriate security rules rather than allowing unrestricted public access.

---

## 3. Enable Firebase Storage

In Firebase Console:

```text
Build
   ↓
Storage
   ↓
Get started
```

Complete the Storage setup.

CloudbaseNotepad uses Firebase Storage for uploaded files.

---

# Firebase Admin SDK

CloudbaseNotepad uses the Firebase Admin SDK to communicate with Firebase from the Python backend.

## Generate Service Account Key

In Firebase Console:

```text
Project Settings
    ↓
Service Accounts
    ↓
Firebase Admin SDK
    ↓
Generate new private key
```

Firebase will download a JSON file.

Example:

```text
cloudbase-notpad-firebase-adminsdk-fbsvc-0e98b6976e.json
```

Copy the JSON file into the CloudbaseNotepad project directory:

```text
CloudbaseNotepad/
│
├── main.py
├── firebase_db.py
├── .env
│
└── cloudbase-notpad-firebase-adminsdk-fbsvc-0e98b6976e.json
```

---

# Environment Configuration

CloudbaseNotepad uses a `.env` file so Firebase credentials do not need to be hard-coded into the Python source code.

Create a file named:

```text
.env
```

Example:

```env
FIREBASE_CREDENTIALS=cloudbase-notpad-firebase-adminsdk-fbsvc-0e98b6976e.json

FLASK_SECRET_KEY=your-random-secret-key
```

The `FIREBASE_CREDENTIALS` value must exactly match the name of your Firebase service-account JSON file.

For example:

```env
FIREBASE_CREDENTIALS=my-firebase-project-firebase-adminsdk-xxxxx.json
```

---

# Flask Secret Key

The Flask secret key is used to protect Flask sessions.

You can generate a secure random key with:

```bat
python -c "import secrets; print(secrets.token_hex(32))"
```

Example output:

```text
9f3a8d2e1c7b5a6f...
```

Put the generated value into `.env`:

```env
FLASK_SECRET_KEY=9f3a8d2e1c7b5a6f...
```

---

# Installation

## Option 1 — Automatic Setup

For Windows users, the easiest method is:

```text
setup_and_run.bat
```

Place the BAT file in the same directory as `main.py`.

Then double-click:

```text
setup_and_run.bat
```

The script checks:

1. Python
2. pip
3. `requirements.txt`
4. Virtual environment
5. Python dependencies
6. Firebase service-account JSON
7. `.env`
8. `main.py`

If something is missing, the script asks for permission before installing or opening the required download page.

---

# Automatic Firebase Detection

The setup script automatically searches for a Firebase Admin SDK file matching:

```text
*-firebase-adminsdk-*.json
```

For example:

```text
user1-firebase-adminsdk-fbsvc-123456.json
```

or:

```text
cloudbase-notpad-firebase-adminsdk-fbsvc-0e98b6976e.json
```

This allows different users to use their own Firebase project without modifying the Python source code.

---

# Option 2 — Manual Installation

Open Command Prompt in the project directory:

```bat
cd C:\Users\Omkar\Desktop\sahil\CloudbaseNotepad
```

Create a virtual environment:

```bat
python -m venv .venv
```

Activate it:

```bat
.venv\Scripts\activate
```

Install dependencies:

```bat
pip install -r requirements.txt
```

Create `.env`:

```text
.env
```

Configure Firebase:

```env
FIREBASE_CREDENTIALS=your-firebase-service-account.json
FLASK_SECRET_KEY=your-secret-key
```

Then start the application:

```bat
python main.py
```

---

# Running the Application

After successful startup, the Flask server will normally be available at:

```text
http://127.0.0.1:5000
```

Open that address in your browser.

Depending on the Flask configuration, the application may also be accessible from another device on the same local network using the computer's local IP address:

```text
http://YOUR-PC-IP:5000
```

For example:

```text
http://10.30.137.252:5000
```

A private IP address such as `10.x.x.x` is normally accessible only from the same local network.

---

# Firebase Database

CloudbaseNotepad uses Firebase Firestore to store application data.

Collections used by the application may include:

```text
users
notes
tags
templates
note_tags
shared_notes
```

Firestore collections are normally created automatically when the application writes the first document.

You do not necessarily need to manually create empty collections.

---

# Firebase Storage

CloudbaseNotepad uses Firebase Storage for uploaded files.

The Python application initializes the Storage bucket using the Firebase Admin SDK.

Make sure the Storage bucket configured in `firebase_db.py` belongs to the same Firebase project as the service-account JSON.

---

# Security

## Never upload Firebase credentials

Never upload the following files to GitHub or another public repository:

```text
.env
```

or:

```text
*-firebase-adminsdk-*.json
```

The Firebase service-account JSON contains sensitive credentials.

---

## Recommended `.gitignore`

Your `.gitignore` should contain:

```gitignore
.env
*-firebase-adminsdk-*.json
.venv/
__pycache__/
```

If your project contains other JSON files that must be committed, avoid using:

```gitignore
*.json
```

because that would ignore all JSON files.

---

# Important Firebase Security Note

The Firebase Admin SDK runs on the server and has privileged access to Firebase.

Never expose the Firebase Admin SDK JSON file to normal application users.

Normal users should interact with the application through the Flask application rather than receiving Firebase Admin credentials.

---

# Troubleshooting

## Error: Firebase credentials are None

If you see:

```text
ValueError: Invalid certificate argument: "None"
```

check your `.env`.

It should contain:

```env
FIREBASE_CREDENTIALS=your-firebase-service-account.json
```

Make sure `.env` is in the same directory as the project.

---

## Check `.env` on Windows

Run:

```bat
dir /a
```

You should see:

```text
.env
```

Make sure it isn't:

```text
.env.txt
```

---

## Test `.env`

Run:

```bat
python -c "from dotenv import load_dotenv; import os; print('env loaded:', load_dotenv()); print('firebase:', os.getenv('FIREBASE_CREDENTIALS'))"
```

Expected output:

```text
env loaded: True
firebase: your-firebase-service-account.json
```

---

## Error: FileNotFoundError

Example:

```text
FileNotFoundError:
No such file or directory:
'your-firebase-service-account.json'
```

Make sure the filename in `.env` exactly matches the JSON filename.

For example:

```text
Actual file:
cloudbase-notpad-firebase-adminsdk-fbsvc-0e98b6976e.json
```

Then:

```env
FIREBASE_CREDENTIALS=cloudbase-notpad-firebase-adminsdk-fbsvc-0e98b6976e.json
```

---

## OpenTelemetry Debug Message

You may see:

```text
DEBUG:google.cloud.storage._opentelemetry_tracing:
This service is instrumented using OpenTelemetry...
```

This is generally a debug/instrumentation message and is not necessarily the cause of an application failure.

Look at the final exception in the traceback to identify the actual error.

---

# Updating Dependencies

To update the project's Python dependencies:

```bat
.venv\Scripts\activate
pip install -r requirements.txt
```

To update an individual package:

```bat
pip install --upgrade package-name
```

After changing dependencies, update `requirements.txt` if appropriate.

---

# Stopping the Application

When the application is running in Command Prompt, press:

```text
CTRL + C
```

to stop the Flask server.

---

# Multiple Firebase Projects

The application can be configured for different Firebase projects without changing the Python source code.

For Firebase Project A:

```env
FIREBASE_CREDENTIALS=project-a-firebase-adminsdk.json
```

For Firebase Project B:

```env
FIREBASE_CREDENTIALS=project-b-firebase-adminsdk.json
```

The Python application can remain unchanged.

Each deployment should use its own Firebase service-account JSON.

---

# Development Workflow

Recommended workflow:

```text
1. Create Firebase project
        ↓
2. Enable Firestore
        ↓
3. Enable Storage
        ↓
4. Generate Firebase Admin SDK key
        ↓
5. Put JSON in project directory
        ↓
6. Configure .env
        ↓
7. Run setup_and_run.bat
        ↓
8. Application starts
        ↓
9. Test user registration/login
        ↓
10. Test note creation
        ↓
11. Test editing/deleting
        ↓
12. Test tags
        ↓
13. Test file uploads
        ↓
14. Verify Firestore data
        ↓
15. Verify Firebase Storage
```

---

# Project Testing

After starting the application, test the following:

* [ ] Register a user
* [ ] Log in
* [ ] Create a note
* [ ] Edit a note
* [ ] Delete a note
* [ ] Search notes
* [ ] Create/use tags
* [ ] Create a template
* [ ] Share a note
* [ ] Upload a file
* [ ] Log out
* [ ] Log in again
* [ ] Verify saved notes
* [ ] Verify Firestore data
* [ ] Verify uploaded files in Firebase Storage

---

# Local Network Access

To access the application from another device on the same Wi-Fi/LAN, the Flask server must listen on an appropriate network interface, for example:

```python
app.run(host="0.0.0.0", port=5000)
```

Then find the computer's local IP:

```bat
ipconfig
```

Look for:

```text
IPv4 Address
```

Example:

```text
10.30.137.252
```

Another device on the same network can then try:

```text
http://10.30.137.252:5000
```

Windows Firewall may need to allow incoming connections to port `5000`.

A private IP such as `10.30.137.252` is not a public Internet address.

---

# Production Deployment

For production use, do not use Flask's development server directly.

Consider deploying the application using a production WSGI server and an appropriate hosting provider.

Before production deployment:

* Use a secure `FLASK_SECRET_KEY`
* Protect Firebase credentials
* Configure proper Firebase security
* Use HTTPS
* Use production WSGI hosting
* Configure environment variables securely
* Do not commit `.env`
* Do not commit Firebase Admin SDK JSON
* Configure backups
* Monitor Firebase usage and billing limits

---

# License

This project can be distributed according to the license chosen by the project owner.

If no license has been added yet, the project should be considered **all rights reserved** until an explicit open-source license is added.

---

# Author

CloudbaseNotepad

Built using:

**Python + Flask + Firebase Firestore + Firebase Storage**
