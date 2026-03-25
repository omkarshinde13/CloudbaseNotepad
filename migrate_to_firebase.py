"""
IMPORTANT NOTE:
This is a one-time migration script to move data from the old MySQL/SQLAlchemy database to Firebase.
Once the migration is complete, this file is no longer needed and can be safely deleted.

The application now uses Firebase exclusively, and the old database code has been removed.
"""

import os
import logging
from app import app, db
from models import User, Note, Tag, Template
import firebase_db

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def migrate_users():
    """Migrate users from SQLAlchemy to Firebase"""
    logger.info("Migrating users...")
    with app.app_context():
        users = User.query.all()
        for user in users:
            # Check if user already exists in Firebase
            existing_user = None
            try:
                firebase_users = firebase_db.db.collection('users').where('username', '==', user.username).stream()
                for fb_user in firebase_users:
                    existing_user = fb_user
                    break
            except Exception as e:
                logger.error(f"Error checking for existing user: {e}")
            
            if existing_user:
                logger.info(f"User {user.username} already exists in Firebase, skipping...")
                continue
                
            try:
                firebase_db.create_user({
                    'id': str(user.id),
                    'username': user.username,
                    'email': user.email,
                    'password_hash': user.password_hash,
                    'has_2fa': user.has_2fa,
                    'two_fa_secret': user.two_fa_secret
                })
                logger.info(f"Migrated user: {user.username}")
            except Exception as e:
                logger.error(f"Failed to migrate user {user.username}: {e}")
    
    logger.info("User migration completed")

def migrate_notes():
    """Migrate notes from SQLAlchemy to Firebase"""
    logger.info("Migrating notes...")
    with app.app_context():
        notes = Note.query.all()
        for note in notes:
            # Check if note already exists in Firebase
            existing_note = None
            try:
                firebase_notes = firebase_db.db.collection('notes').where('title', '==', note.title).where('user_id', '==', str(note.user_id)).stream()
                for fb_note in firebase_notes:
                    existing_note = fb_note
                    break
            except Exception as e:
                logger.error(f"Error checking for existing note: {e}")
            
            if existing_note:
                logger.info(f"Note '{note.title}' for user {note.user_id} already exists in Firebase, skipping...")
                continue
                
            try:
                firebase_db.create_note({
                    'id': str(note.id),
                    'user_id': str(note.user_id),
                    'title': note.title,
                    'content': note.content,
                    'created_at': note.created_at,
                    'updated_at': note.updated_at,
                    'is_pinned': note.is_pinned
                })
                logger.info(f"Migrated note: {note.title}")
            except Exception as e:
                logger.error(f"Failed to migrate note {note.title}: {e}")
    
    logger.info("Note migration completed")

def migrate_tags():
    """Migrate tags from SQLAlchemy to Firebase"""
    logger.info("Migrating tags...")
    with app.app_context():
        tags = Tag.query.all()
        for tag in tags:
            # Check if tag already exists in Firebase
            existing_tag = None
            try:
                firebase_tags = firebase_db.db.collection('tags').where('name', '==', tag.name).stream()
                for fb_tag in firebase_tags:
                    existing_tag = fb_tag
                    break
            except Exception as e:
                logger.error(f"Error checking for existing tag: {e}")
            
            if existing_tag:
                logger.info(f"Tag '{tag.name}' already exists in Firebase, skipping...")
                continue
                
            try:
                firebase_db.create_tag({
                    'id': str(tag.id),
                    'name': tag.name,
                    'color': tag.color
                })
                logger.info(f"Migrated tag: {tag.name}")
            except Exception as e:
                logger.error(f"Failed to migrate tag {tag.name}: {e}")
    
    logger.info("Tag migration completed")

def migrate_note_tag_mappings():
    """Migrate note-tag mappings from SQLAlchemy to Firebase"""
    logger.info("Migrating note-tag mappings...")
    with app.app_context():
        from models import note_tag
        
        # We need to create a session to query the association table
        from sqlalchemy.sql import select
        conn = db.engine.connect()
        mappings = conn.execute(select(note_tag.c.note_id, note_tag.c.tag_id)).fetchall()
        
        for mapping in mappings:
            note_id, tag_id = mapping
            
            try:
                # Check if mapping already exists
                mapping_ref = firebase_db.db.collection('note_tags').document(f"{note_id}_{tag_id}")
                if mapping_ref.get().exists:
                    logger.info(f"Mapping for note {note_id} and tag {tag_id} already exists, skipping...")
                    continue
                
                firebase_db.add_tag_to_note(str(note_id), str(tag_id))
                logger.info(f"Migrated mapping: note {note_id} - tag {tag_id}")
            except Exception as e:
                logger.error(f"Failed to migrate mapping for note {note_id} and tag {tag_id}: {e}")
        
        conn.close()
    
    logger.info("Note-tag mapping migration completed")

def migrate_templates():
    """Migrate templates from SQLAlchemy to Firebase"""
    logger.info("Migrating templates...")
    with app.app_context():
        templates = Template.query.all()
        for template in templates:
            # Check if template already exists in Firebase
            existing_template = None
            try:
                firebase_templates = firebase_db.db.collection('templates').where('name', '==', template.name).stream()
                for fb_template in firebase_templates:
                    existing_template = fb_template
                    break
            except Exception as e:
                logger.error(f"Error checking for existing template: {e}")
            
            if existing_template:
                logger.info(f"Template '{template.name}' already exists in Firebase, skipping...")
                continue
                
            try:
                firebase_db.create_template({
                    'id': str(template.id),
                    'name': template.name,
                    'content': template.content,
                    'description': template.description if template.description else ""
                })
                logger.info(f"Migrated template: {template.name}")
            except Exception as e:
                logger.error(f"Failed to migrate template {template.name}: {e}")
    
    logger.info("Template migration completed")

def migrate_all():
    """Migrate all data from SQLAlchemy to Firebase"""
    logger.info("Starting full migration to Firebase...")
    
    try:
        migrate_users()
        migrate_tags()
        migrate_notes()
        migrate_note_tag_mappings()
        migrate_templates()
        logger.info("Migration to Firebase completed successfully")
    except Exception as e:
        logger.error(f"Migration failed: {e}")

if __name__ == "__main__":
    migrate_all() 