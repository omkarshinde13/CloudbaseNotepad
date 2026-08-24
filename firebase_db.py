import os
import firebase_admin
from dotenv import load_dotenv
from firebase_admin import credentials, firestore, storage
from datetime import datetime

# Initialize Firebase using the service account file
load_dotenv()
firebase_credentials = os.getenv("FIREBASE_CREDENTIALS")
cred = credentials.Certificate(firebase_credentials)


firebase_app = firebase_admin.initialize_app(cred, {
    'storageBucket': 'cloudbasenotepad.appspot.com'
})

# Get Firestore database instance
db = firestore.client()

# Get storage bucket
bucket = storage.bucket()

# Helper function to convert Firestore timestamps to Python datetime
def timestamp_to_datetime(timestamp):
    """
    Convert various timestamp formats to Python datetime
    Handles Firestore SERVER_TIMESTAMP, DatetimeWithNanoseconds, 
    string formats, and None values safely
    """
    if timestamp is None:
        return datetime.now()
        
    try:
        # Handle Firestore SERVER_TIMESTAMP
        if hasattr(timestamp, 'seconds'):
            return datetime.fromtimestamp(timestamp.seconds)
            
        # Handle DatetimeWithNanoseconds object
        elif hasattr(timestamp, '_nanoseconds'):
            return datetime.fromtimestamp(timestamp._seconds)
            
        # Handle datetime object
        elif isinstance(timestamp, datetime):
            return timestamp
            
        # Handle string timestamps
        elif isinstance(timestamp, str):
            # Try different string formats
            formats = [
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%d %H:%M:%S.%f',
                '%Y-%m-%dT%H:%M:%S',
                '%Y-%m-%dT%H:%M:%S.%f',
                '%Y-%m-%d'
            ]
            
            for fmt in formats:
                try:
                    return datetime.strptime(timestamp, fmt)
                except ValueError:
                    continue
                    
            # If no format matches, default to current time
            return datetime.now()
            
        # Handle numeric timestamps (seconds since epoch)
        elif isinstance(timestamp, (int, float)):
            return datetime.fromtimestamp(timestamp)
    except Exception as e:
        print(f"Error converting timestamp: {e}")
        
    # Default fallback
    return datetime.now()

# User operations
def get_user(user_id):
    """Get user document by ID"""
    user_ref = db.collection('users').document(str(user_id))
    user = user_ref.get()
    if user.exists:
        return user.to_dict()
    return None

def create_user(user_data):
    """Create new user document"""
    # Generate a new document ID if not provided
    if 'id' not in user_data:
        new_user_ref = db.collection('users').document()
        user_data['id'] = new_user_ref.id
    else:
        new_user_ref = db.collection('users').document(str(user_data['id']))
    
    # Add creation timestamp
    user_data['created_at'] = firestore.SERVER_TIMESTAMP
    
    # Store in Firestore
    new_user_ref.set(user_data)
    return user_data

def update_user(user_id, user_data):
    """Update existing user document"""
    user_ref = db.collection('users').document(str(user_id))
    
    # Add update timestamp
    user_data['updated_at'] = firestore.SERVER_TIMESTAMP
    
    # Update in Firestore
    user_ref.update(user_data)
    return True

def delete_user(user_id):
    """Delete user document"""
    user_ref = db.collection('users').document(str(user_id))
    user_ref.delete()
    return True

# Note operations
def get_note(note_id):
    """Get note document by ID"""
    note_ref = db.collection('notes').document(note_id)
    note = note_ref.get()
    if note.exists:
        return note.to_dict()
    return None

def get_notes_by_user(user_id):
    """Get all notes for a user"""
    notes_ref = db.collection('notes').where('user_id', '==', str(user_id))
    notes = notes_ref.stream()
    return [note.to_dict() for note in notes]

def create_note(note_data):
    """Create new note document"""
    # Generate a new document ID if not provided
    if 'id' not in note_data:
        new_note_ref = db.collection('notes').document()
        note_data['id'] = new_note_ref.id
    else:
        new_note_ref = db.collection('notes').document(str(note_data['id']))
    
    # Add creation and update timestamps
    note_data['created_at'] = firestore.SERVER_TIMESTAMP
    note_data['updated_at'] = firestore.SERVER_TIMESTAMP
    
    # Store in Firestore
    new_note_ref.set(note_data)
    return note_data

def update_note(note_id, note_data):
    """Update existing note document"""
    note_ref = db.collection('notes').document(str(note_id))
    
    # Add update timestamp
    note_data['updated_at'] = firestore.SERVER_TIMESTAMP
    
    # Update in Firestore
    note_ref.update(note_data)
    return True

def delete_note(note_id):
    """Delete note document"""
    note_ref = db.collection('notes').document(str(note_id))
    note_ref.delete()
    return True

# Tag operations
def get_tags():
    """Get all tags"""
    tags_ref = db.collection('tags')
    tags = tags_ref.stream()
    return [tag.to_dict() for tag in tags]

def create_tag(tag_data):
    """Create new tag document"""
    # Generate a new document ID if not provided
    if 'id' not in tag_data:
        new_tag_ref = db.collection('tags').document()
        tag_data['id'] = new_tag_ref.id
    else:
        new_tag_ref = db.collection('tags').document(str(tag_data['id']))
    
    # Store in Firestore
    new_tag_ref.set(tag_data)
    return tag_data

def delete_tag(tag_id):
    """Delete tag document"""
    tag_ref = db.collection('tags').document(str(tag_id))
    tag_ref.delete()
    return True

# Note-Tag mapping operations
def add_tag_to_note(note_id, tag_id):
    """Add tag to note"""
    mapping_ref = db.collection('note_tags').document(f"{note_id}_{tag_id}")
    mapping_ref.set({
        'note_id': str(note_id),
        'tag_id': str(tag_id),
        'created_at': firestore.SERVER_TIMESTAMP
    })
    return True

def remove_tag_from_note(note_id, tag_id):
    """Remove tag from note"""
    mapping_ref = db.collection('note_tags').document(f"{note_id}_{tag_id}")
    mapping_ref.delete()
    return True

def get_tags_for_note(note_id):
    """Get all tags for a note"""
    mappings_ref = db.collection('note_tags').where('note_id', '==', str(note_id))
    mappings = mappings_ref.stream()
    
    # Get tag IDs from mappings
    tag_ids = [mapping.to_dict()['tag_id'] for mapping in mappings]
    
    # Get tag details
    tags = []
    for tag_id in tag_ids:
        tag_ref = db.collection('tags').document(tag_id)
        tag = tag_ref.get()
        if tag.exists:
            tags.append(tag.to_dict())
    
    return tags

# Template operations
def get_templates():
    """Get all templates"""
    templates_ref = db.collection('templates')
    templates = templates_ref.stream()
    return [template.to_dict() for template in templates]

def create_template(template_data):
    """Create new template document"""
    try:
        # Generate a new document ID if not provided
        if 'id' not in template_data:
            new_template_ref = db.collection('templates').document()
            template_data['id'] = new_template_ref.id
        else:
            new_template_ref = db.collection('templates').document(str(template_data['id']))
        
        # Check if document already exists
        existing = new_template_ref.get()
        if existing.exists:
            # Document exists, update it
            new_template_ref.update(template_data)
        else:
            # Document doesn't exist, create it
            new_template_ref.set(template_data)
        
        return template_data
    except Exception as e:
        print(f"Error creating template: {e}")
        # Return the data anyway so the app can continue
        return template_data

def update_template(template_id, template_data):
    """Update existing template document"""
    try:
        template_ref = db.collection('templates').document(str(template_id))
        # Check if the document exists first
        doc = template_ref.get()
        if doc.exists:
            template_ref.update(template_data)
            return True
        else:
            # If it doesn't exist, create it
            template_ref.set(template_data)
            return True
    except Exception as e:
        print(f"Error updating template: {e}")
        return False

def delete_template(template_id):
    """Delete template document"""
    template_ref = db.collection('templates').document(str(template_id))
    template_ref.delete()
    return True

# File storage operations
def upload_file(file_path, destination_path):
    """Upload file to Firebase Storage"""
    blob = bucket.blob(destination_path)
    blob.upload_from_filename(file_path)
    # Make file publicly accessible
    blob.make_public()
    return blob.public_url

def delete_file(file_path):
    """Delete file from Firebase Storage"""
    blob = bucket.blob(file_path)
    blob.delete()
    return True

# Shared notes operations
def share_note(note_id, shared_by_id, shared_to_id):
    """Share a note with another user"""
    # Create a unique ID for this share
    share_id = f"{note_id}_{shared_to_id}"
    share_ref = db.collection('shared_notes').document(share_id)
    
    # Check if already shared
    existing_share = share_ref.get()
    if existing_share.exists:
        return False  # Already shared
    
    # Store share details
    share_ref.set({
        'note_id': str(note_id),
        'shared_by': str(shared_by_id),
        'shared_to': str(shared_to_id),
        'shared_at': firestore.SERVER_TIMESTAMP,
        'share_id': share_id
    })
    return True

def unshare_note(note_id, shared_by_id, shared_to_id):
    """Remove note sharing with a user"""
    share_id = f"{note_id}_{shared_to_id}"
    share_ref = db.collection('shared_notes').document(share_id)
    
    # Check if share exists
    existing_share = share_ref.get()
    if not existing_share.exists:
        return False  # Share doesn't exist
    
    # Verify ownership
    share_data = existing_share.to_dict()
    if share_data.get('shared_by') != str(shared_by_id):
        return False  # Not authorized to unshare
    
    # Delete the share
    share_ref.delete()
    return True

def get_notes_shared_with_user(user_id):
    """Get notes that have been shared with a user"""
    shares_ref = db.collection('shared_notes').where('shared_to', '==', str(user_id))
    shares = shares_ref.stream()
    
    # Extract note IDs
    note_ids = [share.to_dict().get('note_id') for share in shares]
    
    # Get the notes
    shared_notes = []
    for note_id in note_ids:
        note = get_note(note_id)
        if note:
            # Add sharing metadata
            share = db.collection('shared_notes').document(f"{note_id}_{user_id}").get().to_dict()
            if share:
                note['shared_by'] = share.get('shared_by')
                note['shared_at'] = share.get('shared_at')
            shared_notes.append(note)
    
    return shared_notes

def get_notes_shared_by_user(user_id, note_id=None):
    """Get users a note has been shared with"""
    if note_id:
        # Get shares for a specific note
        shares_ref = db.collection('shared_notes').where('note_id', '==', str(note_id)).where('shared_by', '==', str(user_id))
    else:
        # Get all shares by this user
        shares_ref = db.collection('shared_notes').where('shared_by', '==', str(user_id))
    
    shares = shares_ref.stream()
    
    # Get user details for each share
    shared_with = []
    for share in shares:
        share_data = share.to_dict()
        user_id = share_data.get('shared_to')
        user = get_user(user_id)
        if user:
            # Add sharing metadata
            user['shared_at'] = share_data.get('shared_at')
            user['note_id'] = share_data.get('note_id')
            user['share_id'] = share_data.get('share_id')
            shared_with.append(user)
    
    return shared_with 