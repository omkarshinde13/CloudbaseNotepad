import re
import random
import uuid
from datetime import datetime
from flask_login import UserMixin
from app import login_manager
import firebase_db

class User(UserMixin):
    def __init__(self, id=None, username=None, email=None, password_hash=None, has_2fa=False, two_fa_secret=None):
        self.id = str(id) if id else str(uuid.uuid4())
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.has_2fa = has_2fa
        self.two_fa_secret = two_fa_secret
    
    @staticmethod
    def get_by_username(username):
        """Get user by username from Firebase"""
        users_ref = firebase_db.db.collection('users').where('username', '==', username)
        users = users_ref.stream()
        for user in users:
            user_data = user.to_dict()
            return User(
                id=user_data.get('id'),
                username=user_data.get('username'),
                email=user_data.get('email'),
                password_hash=user_data.get('password_hash'),
                has_2fa=user_data.get('has_2fa', False),
                two_fa_secret=user_data.get('two_fa_secret')
            )
        return None
    
    @staticmethod
    def get_by_id(user_id):
        """Get user by ID from Firebase"""
        user_data = firebase_db.get_user(user_id)
        if user_data:
                return User(
                id=user_data.get('id'),
                username=user_data.get('username'),
                email=user_data.get('email'),
                password_hash=user_data.get('password_hash'),
                has_2fa=user_data.get('has_2fa', False),
                two_fa_secret=user_data.get('two_fa_secret')
                )
        return None
    
    @staticmethod
    def get_by_email(email):
        users = firebase_db.get_users()
        for user in users:
            if user.get('email') == email:
                return User(**user)
        return None
        
    def save(self):
        """Save user to Firebase"""
        user_data = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'password_hash': self.password_hash,
            'has_2fa': self.has_2fa,
            'two_fa_secret': self.two_fa_secret
        }
        if firebase_db.get_user(self.id):
            firebase_db.update_user(self.id, user_data)
        else:
            firebase_db.create_user(user_data)
        return self
    
    def delete(self):
        """Delete user from Firebase"""
        firebase_db.delete_user(self.id)
        return True

class Tag:
    def __init__(self, id=None, name=None, color="#5446f3"):
        self.id = str(id) if id else str(uuid.uuid4())
        self.name = name
        self.color = color
    
    @staticmethod
    def get_all():
        """Get all tags from Firebase"""
        tags_data = firebase_db.get_tags()
        return [Tag(
            id=tag.get('id'),
            name=tag.get('name'),
            color=tag.get('color', "#5446f3")
        ) for tag in tags_data]
    
    def save(self):
        """Save tag to Firebase"""
        tag_data = {
            'id': self.id,
            'name': self.name,
            'color': self.color
        }
        firebase_db.create_tag(tag_data)
        return self
    
    def delete(self):
        """Delete tag from Firebase"""
        firebase_db.delete_tag(self.id)
        return True

class Template:
    def __init__(self, id=None, name=None, content=None, description=""):
        self.id = str(id) if id else str(uuid.uuid4())
        self.name = name
        self.content = content
        self.description = description
        
    @staticmethod
    def get_all():
        """Get all templates from Firebase"""
        templates_data = firebase_db.get_templates()
        return [Template(
            id=template.get('id'),
            name=template.get('name'),
            content=template.get('content'),
            description=template.get('description', "")
        ) for template in templates_data]
    
    def save(self):
        """Save template to Firebase"""
        template_data = {
            'id': self.id,
            'name': self.name,
            'content': self.content,
            'description': self.description
        }
        try:
            # Check if template exists by ID
            existing = firebase_db.db.collection('templates').document(self.id).get()
            if existing.exists:
                firebase_db.update_template(self.id, template_data)
            else:
                # Create new template with generated ID
                firebase_db.create_template(template_data)
            return self
        except Exception as e:
            print(f"Error saving template: {e}")
            return self
    
    def delete(self):
        """Delete template from Firebase"""
        firebase_db.delete_template(self.id)
        return True

class Note:
    def __init__(self, id=None, user_id=None, title=None, content=None, created_at=None, updated_at=None, is_pinned=False):
        self.id = str(id) if id else str(uuid.uuid4())
        self.user_id = str(user_id) if user_id else None
        self.title = title
        self.content = content
        self.created_at = created_at
        self.updated_at = updated_at
        self.is_pinned = is_pinned
        self.shared_by = None  # For shared notes
        self.shared_at = None  # For shared notes
    
    @staticmethod
    def get_by_id(note_id):
        """Get note by ID from Firebase"""
        note_data = firebase_db.get_note(note_id)
        if note_data:
            return Note(
                id=note_data.get('id'),
                user_id=note_data.get('user_id'),
                title=note_data.get('title'),
                content=note_data.get('content'),
                created_at=firebase_db.timestamp_to_datetime(note_data.get('created_at')),
                updated_at=firebase_db.timestamp_to_datetime(note_data.get('updated_at')),
                is_pinned=note_data.get('is_pinned', False)
            )
        return None
    
    @staticmethod
    def get_by_user_id(user_id):
        """Get all notes for a user from Firebase"""
        notes_data = firebase_db.get_notes_by_user(user_id)
        return [Note(
            id=note.get('id'),
            user_id=note.get('user_id'),
            title=note.get('title'),
            content=note.get('content'),
            created_at=firebase_db.timestamp_to_datetime(note.get('created_at')),
            updated_at=firebase_db.timestamp_to_datetime(note.get('updated_at')),
            is_pinned=note.get('is_pinned', False)
        ) for note in notes_data]
    
    def save(self):
        """Save note to Firebase"""
        note_data = {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'content': self.content,
            'is_pinned': self.is_pinned
        }
        if firebase_db.get_note(self.id):
            firebase_db.update_note(self.id, note_data)
        else:
            firebase_db.create_note(note_data)
        return self
    
    def delete(self):
        """Delete note from Firebase"""
        firebase_db.delete_note(self.id)
        return True
    
    def get_tags(self):
        """Get tags for this note"""
        return firebase_db.get_tags_for_note(self.id)
        
    def get_word_count(self):
        """Get the word count of the note content after removing HTML tags"""
        if not self.content:
            return 0
        # Remove HTML tags and count words
        text = re.sub(r'<[^>]+>', '', self.content)
        return len(text.split())
        
    # Sharing methods
    def share_with_user(self, user_id):
        """Share this note with another user"""
        return firebase_db.share_note(self.id, self.user_id, user_id)
        
    def unshare_with_user(self, user_id):
        """Remove sharing with a user"""
        return firebase_db.unshare_note(self.id, self.user_id, user_id)
        
    def get_shared_users(self):
        """Get list of users this note is shared with"""
        return firebase_db.get_notes_shared_by_user(self.user_id, self.id)
        
    @staticmethod
    def get_shared_with_user(user_id):
        """Get all notes shared with a user"""
        notes_data = firebase_db.get_notes_shared_with_user(user_id)
        return [Note(
            id=note.get('id'),
            user_id=note.get('user_id'),
            title=note.get('title'),
            content=note.get('content'),
            created_at=firebase_db.timestamp_to_datetime(note.get('created_at')),
            updated_at=firebase_db.timestamp_to_datetime(note.get('updated_at')),
            is_pinned=note.get('is_pinned', False)
        ) for note in notes_data]
        
    def is_shared_with(self, user_id):
        """Check if this note is shared with a specific user"""
        shared_users = self.get_shared_users()
        return any(user.get('id') == str(user_id) for user in shared_users)

# Setup user loader for Flask-Login
@login_manager.user_loader
def load_user(user_id):
    return User.get_by_id(user_id)

# Initialize Firebase with default templates if needed
def init_firebase_templates():
    try:
        templates = firebase_db.get_templates()
        if not templates:
            # Meeting notes template
            meeting_template = Template(
                name='Meeting Notes',
                content='<h1>Meeting Notes</h1><h2>Date: </h2><h2>Attendees:</h2><ul><li></li></ul><h2>Agenda:</h2><ol><li></li></ol><h2>Action Items:</h2><ul><li></li></ul>',
                description='Template for meeting notes with sections for date, attendees, agenda, and action items.'
            )
            
            # To-do list template
            todo_template = Template(
                name='To-Do List',
                content='<h1>To-Do List</h1><ul><li>[ ] Task 1</li><li>[ ] Task 2</li><li>[ ] Task 3</li></ul>',
                description='Simple to-do list with checkboxes for tracking tasks.'
            )
            
            # Project plan template
            project_template = Template(
                name='Project Plan',
                content='<h1>Project Plan</h1><h2>Project Name: </h2><h2>Description:</h2><p></p><h2>Objectives:</h2><ul><li></li></ul><h2>Timeline:</h2><ul><li>Start Date: </li><li>End Date: </li></ul><h2>Milestones:</h2><ol><li></li></ol><h2>Resources Needed:</h2><ul><li></li></ul>',
                description='Comprehensive project planning template with sections for objectives, timeline, milestones, and resources.'
            )
            
            # Save templates to Firebase
            meeting_template.save()
            todo_template.save()
            project_template.save()
            print("Default templates initialized in Firebase")
    except Exception as e:
        print(f"Error initializing templates: {e}")
        # Continue without templates if there's an error
