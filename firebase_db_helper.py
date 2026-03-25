import os
import json
from datetime import datetime
from app import firebase_db

class FirebaseHelper:
    """Helper class for Firebase database operations"""
    
    @staticmethod
    def save_user(user_data):
        """Save user to Firebase"""
        user_id = user_data.get('id')
        if not user_id:
            return False
            
        try:
            firebase_db.child('users').child(str(user_id)).set(user_data)
            return True
        except Exception as e:
            print(f"Error saving user to Firebase: {e}")
            return False
    
    @staticmethod
    def get_user(user_id):
        """Get user from Firebase by ID"""
        try:
            # Convert to string for Firebase
            user_id_str = str(user_id)
            
            # First try direct lookup by ID
            user_data = firebase_db.child('users').child(user_id_str).get()
            if user_data:
                return user_data
            
            # If that fails, try to find by 'id' property in data
            all_users = firebase_db.child('users').get() or {}
            if isinstance(all_users, dict):
                for _, user_data in all_users.items():
                    if user_data and user_data.get('id') == user_id or user_data.get('id') == int(user_id_str):
                        return user_data
            
            return None
        except Exception as e:
            print(f"Error getting user from Firebase: {e}")
            return None
    
    @staticmethod
    def get_user_by_username(username):
        """Get user from Firebase by username"""
        try:
            users = firebase_db.child('users').get()
            if not users:
                return None
                
            # Handle different response types from Firebase
            if isinstance(users, dict):
                # Dictionary response
                for user_id, user_data in users.items():
                    if user_data.get('username') == username:
                        return user_data
            elif isinstance(users, list):
                # List response (sometimes Firebase returns indexed lists)
                for i, user_data in enumerate(users):
                    if user_data and user_data.get('username') == username:
                        return user_data
            return None
        except Exception as e:
            print(f"Error getting user by username from Firebase: {e}")
            return None
    
    @staticmethod
    def save_note(note_data):
        """Save note to Firebase"""
        note_id = note_data.get('id')
        if not note_id:
            return False
            
        try:
            # Format timestamps as strings if they are datetime objects
            if isinstance(note_data.get('created_at'), datetime):
                note_data['created_at'] = note_data['created_at'].isoformat()
            if isinstance(note_data.get('updated_at'), datetime):
                note_data['updated_at'] = note_data['updated_at'].isoformat()
                
            firebase_db.child('notes').child(str(note_id)).set(note_data)
            return True
        except Exception as e:
            print(f"Error saving note to Firebase: {e}")
            return False
    
    @staticmethod
    def get_note(note_id):
        """Get note from Firebase by ID"""
        try:
            return firebase_db.child('notes').child(str(note_id)).get()
        except Exception as e:
            print(f"Error getting note from Firebase: {e}")
            return None
    
    @staticmethod
    def get_notes_by_user(user_id):
        """Get all notes for a specific user"""
        try:
            all_notes = firebase_db.child('notes').get()
            if not all_notes:
                return []
                
            user_notes = []
            # Handle different response types from Firebase
            if isinstance(all_notes, dict):
                # Dictionary response
                for note_id, note_data in all_notes.items():
                    if note_data.get('user_id') == user_id:
                        # Add the id to the data
                        note_data['id'] = note_id
                        user_notes.append(note_data)
            elif isinstance(all_notes, list):
                # List response (sometimes Firebase returns indexed lists)
                for i, note_data in enumerate(all_notes):
                    if note_data and note_data.get('user_id') == user_id:
                        # Add the id to the data
                        note_data['id'] = i
                        user_notes.append(note_data)
                    
            # Sort notes with pinned notes first, then by updated_at
            user_notes.sort(key=lambda x: (not x.get('is_pinned', False), x.get('updated_at')), reverse=True)
            return user_notes
        except Exception as e:
            print(f"Error getting user notes from Firebase: {e}")
            return []
    
    @staticmethod
    def save_tag(tag_data):
        """Save tag to Firebase"""
        tag_id = tag_data.get('id')
        if not tag_id:
            return False
            
        try:
            firebase_db.child('tags').child(str(tag_id)).set(tag_data)
            return True
        except Exception as e:
            print(f"Error saving tag to Firebase: {e}")
            return False
    
    @staticmethod
    def get_tag(tag_id):
        """Get tag from Firebase by ID"""
        try:
            return firebase_db.child('tags').child(str(tag_id)).get()
        except Exception as e:
            print(f"Error getting tag from Firebase: {e}")
            return None
    
    @staticmethod
    def get_all_tags():
        """Get all tags from Firebase"""
        try:
            tags = firebase_db.child('tags').get()
            if not tags:
                return {}
                
            # Handle different response types
            if isinstance(tags, list):
                # Convert list to dictionary
                result = {}
                for i, tag in enumerate(tags):
                    if tag:
                        result[str(i)] = tag
                return result
            return tags
        except Exception as e:
            print(f"Error getting all tags from Firebase: {e}")
            return {}
    
    @staticmethod
    def save_tag_note_mapping(tag_id, note_id):
        """Save tag to note mapping"""
        try:
            # Get existing mappings for this tag
            mappings = firebase_db.child('note_tag_mapping').child(str(tag_id)).get()
            
            # If no mappings exist, create a new list with this note
            if not mappings:
                mappings = [str(note_id)]
            elif isinstance(mappings, list):
                # If mappings exist and note is not already there, add it
                if str(note_id) not in mappings:
                    mappings.append(str(note_id))
            else:
                # Handle unexpected mapping format
                mappings = [str(note_id)]
                    
            # Save the updated mappings
            firebase_db.child('note_tag_mapping').child(str(tag_id)).set(mappings)
            return True
        except Exception as e:
            print(f"Error saving tag-note mapping to Firebase: {e}")
            return False
    
    @staticmethod
    def get_notes_by_tag(tag_id):
        """Get all notes with a specific tag"""
        try:
            # Get note IDs for this tag
            note_ids = firebase_db.child('note_tag_mapping').child(str(tag_id)).get()
            
            if not note_ids:
                return []
                
            # Get each note by ID
            notes = []
            for note_id in note_ids:
                note = FirebaseHelper.get_note(note_id)
                if note:
                    # Add the id to the data
                    note['id'] = note_id
                    notes.append(note)
                    
            return notes
        except Exception as e:
            print(f"Error getting notes by tag from Firebase: {e}")
            return []
    
    @staticmethod
    def delete_note(note_id):
        """Delete a note from Firebase"""
        try:
            # Remove the note
            firebase_db.child('notes').child(str(note_id)).remove()
            
            # Remove from tag mappings
            all_mappings = firebase_db.child('note_tag_mapping').get()
            if all_mappings:
                if isinstance(all_mappings, dict):
                    for tag_id, note_ids in all_mappings.items():
                        if isinstance(note_ids, list) and str(note_id) in note_ids:
                            note_ids.remove(str(note_id))
                            firebase_db.child('note_tag_mapping').child(tag_id).set(note_ids)
                elif isinstance(all_mappings, list):
                    for i, mapping in enumerate(all_mappings):
                        if mapping and isinstance(mapping, list) and str(note_id) in mapping:
                            mapping.remove(str(note_id))
                            firebase_db.child('note_tag_mapping').child(str(i)).set(mapping)
            
            # Remove from shared notes
            shared = firebase_db.child('shared_notes').child(str(note_id)).get()
            if shared:
                firebase_db.child('shared_notes').child(str(note_id)).remove()
                
            return True
        except Exception as e:
            print(f"Error deleting note from Firebase: {e}")
            return False

# Export a singleton instance
firebase_helper = FirebaseHelper() 