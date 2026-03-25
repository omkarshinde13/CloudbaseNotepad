import logging
import io
import os
from datetime import datetime
import re

from flask import render_template, redirect, url_for, flash, request, send_file, jsonify
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.exceptions import HTTPException

from app import app, get_timestamp
import firebase_db
from forms import (LoginForm, RegistrationForm, NoteForm, SearchForm, TagForm, 
                  TemplateForm, ShareNoteForm, ExportNoteForm, ChangePasswordForm,
                  PasswordResetForm, PasswordResetConfirmForm)
from models import User, Note, Tag, Template

# Home route redirects to login
@app.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    
    if form.validate_on_submit():
        username = form.username.data
        password = form.password.data
        
        user = User.get_by_username(username)
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Login successful!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('dashboard'))
        else:
            flash('Login unsuccessful. Please check username and password.', 'danger')
    
    return render_template('login.html', form=form)

# Register route
@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = RegistrationForm()
    
    if form.validate_on_submit():
        hashed_password = generate_password_hash(form.password.data)
        
        # Check if username already exists
        existing_user = User.get_by_username(form.username.data)
        if existing_user:
            flash('Username already exists. Please choose a different one.', 'danger')
            return render_template('register.html', form=form)
        
        # Create new user
        new_user = User(
            username=form.username.data,
            email=form.email.data,
            password_hash=hashed_password
        )
        new_user.save()
        
        flash(f'Account created for {form.username.data}! You can now log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html', form=form)

# Logout route
@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

# Dashboard route
@app.route('/dashboard')
@login_required
def dashboard():
    try:
        # Get current datetime for use in template
        now = datetime.now()
        
        # Get user notes
        user_notes = Note.get_by_user_id(current_user.id)
        
        # Sanitize notes to handle potential missing or invalid data
        sanitized_notes = []
        for note in user_notes:
            # Ensure content exists
            if not note.content:
                note.content = ""
                
            # Ensure datetime objects exist
            if note.created_at is None:
                note.created_at = datetime.now()
            if note.updated_at is None:
                note.updated_at = note.created_at
                
            # Convert any string timestamps to datetime if needed
            if isinstance(note.created_at, str):
                try:
                    note.created_at = datetime.strptime(note.created_at, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    note.created_at = datetime.now()
                    
            if isinstance(note.updated_at, str):
                try:
                    note.updated_at = datetime.strptime(note.updated_at, '%Y-%m-%d %H:%M:%S')
                except ValueError:
                    note.updated_at = datetime.now()
            
            # Ensure timezone consistency - convert to naive datetime if it has timezone info
            if hasattr(note.updated_at, 'tzinfo') and note.updated_at.tzinfo is not None:
                note.updated_at = note.updated_at.replace(tzinfo=None)
            if hasattr(note.created_at, 'tzinfo') and note.created_at.tzinfo is not None:
                note.created_at = note.created_at.replace(tzinfo=None)
            
            sanitized_notes.append(note)
        
        # Get shared notes count
        shared_notes = Note.get_shared_with_user(current_user.id)
        shared_notes_count = len(shared_notes)
        
        # Create search form
        search_form = SearchForm()
        
        # Set default search query value
        search_query = request.args.get('query', '')
        
        return render_template('dashboard.html', 
                             notes=sanitized_notes, 
                             search_form=search_form,
                             shared_notes_count=shared_notes_count,
                             search_query=search_query,
                             now=now)
                             
    except Exception as e:
        # Log the error for debugging
        app.logger.error(f"Dashboard error: {str(e)}")
        
        # Render error template with helpful message
        return render_template('error.html',
                              title='Dashboard Error',
                              message='We encountered a problem loading your notes. Our team has been notified.',
                              icon='fa-exclamation-circle',
                              action_url=url_for('dashboard'),
                              action_text='Try Again'), 500

# Profile route
@app.route('/profile')
@login_required
def profile():
    # Get user notes count and other statistics
    user_notes = Note.get_by_user_id(current_user.id)
    note_count = len(user_notes)
    
    # Generate user profile data
    user_data = {
        'username': current_user.username,
        'email': current_user.email,
        'note_count': note_count,
        'member_since': 'March 2025',  # This would normally come from a timestamp in the user record
    }
    
    return render_template('profile.html', user=user_data)

# Change password route
@app.route('/profile/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    form = ChangePasswordForm()
    
    if form.validate_on_submit():
        # Verify current password
        if check_password_hash(current_user.password_hash, form.current_password.data):
            # Update password
            new_hash = generate_password_hash(form.new_password.data)
            current_user.password_hash = new_hash
            
            # Save to Firebase
            user_data = {
                'id': current_user.id,
                'username': current_user.username,
                'email': current_user.email,
                'password_hash': new_hash,
                'has_2fa': current_user.has_2fa,
                'two_fa_secret': current_user.two_fa_secret
            }
            firebase_db.update_user(current_user.id, user_data)
            
            flash('Your password has been updated!', 'success')
            return redirect(url_for('profile'))
        else:
            flash('Current password is incorrect.', 'danger')
    
    return render_template('change_password.html', form=form)

# Create/edit note route
@app.route('/note', methods=['GET', 'POST'])
@app.route('/note/<note_id>', methods=['GET', 'POST'])
@login_required
def note(note_id=None):
    form = NoteForm()
    note_obj = None
    
    # If a template_id is provided in the URL query parameters,
    # load the template content for a new note
    template_id = request.args.get('template_id')
    template = None
    if template_id:
        template = Template.get_all()
        for t in template:
            if t.id == template_id:
                template = t
                break
    
    if note_id:
        # Editing existing note
        note_obj = Note.get_by_id(note_id)
        if not note_obj or note_obj.user_id != current_user.id:
            # For now, disable shared notes until we implement them in Firebase
            flash('Note not found or access denied.', 'danger')
            return redirect(url_for('dashboard'))
        
        if request.method == 'GET':
            form.title.data = note_obj.title
            form.content.data = note_obj.content
            form.is_pinned.data = note_obj.is_pinned
            
            # Get tags for this note
            note_tags = note_obj.get_tags()
            if note_tags:
                form.tags.data = [tag.get('id') for tag in note_tags]
    elif template and request.method == 'GET':
        # Fill form with template content for new note
        form.title.data = template.name
        form.content.data = template.content
    
    if form.validate_on_submit():
        if note_id:
            # Update existing note
            note_obj.title = form.title.data
            note_obj.content = form.content.data
            note_obj.is_pinned = form.is_pinned.data
            note_obj.save()
            
            # Update tags (need to implement in Firebase)
            # For now, just save the note without tags
            flash('Note updated!', 'success')
        else:
            # Create new note
            new_note = Note(
                user_id=current_user.id,
                title=form.title.data,
                content=form.content.data,
                is_pinned=form.is_pinned.data
            )
            new_note.save()
            
            # Add tags to the new note (implement later)
            flash('Note created!', 'success')
        
        return redirect(url_for('dashboard'))
    
    # Get all templates for the template selector
    all_templates = Template.get_all()
    
    # Get word count for the current note
    word_count = note_obj.get_word_count() if note_obj else 0
    
    return render_template('note.html', form=form, note=note_obj, templates=all_templates, word_count=word_count)

# Delete note route
@app.route('/note/<note_id>/delete', methods=['POST'])
@login_required
def delete_note(note_id):
    note_obj = Note.get_by_id(note_id)
    
    if not note_obj or note_obj.user_id != current_user.id:
        flash('Note not found or access denied.', 'danger')
    else:
        # Delete the note from Firebase
        note_obj.delete()
        flash('Note deleted!', 'success')
    
    return redirect(url_for('dashboard'))

# Toggle pin status
@app.route('/note/<note_id>/pin', methods=['POST'])
@login_required
def toggle_pin(note_id):
    note_obj = Note.get_by_id(note_id)
    
    if not note_obj or note_obj.user_id != current_user.id:
        flash('Note not found or access denied.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Toggle is_pinned status
    note_obj.is_pinned = not note_obj.is_pinned
    note_obj.save()
    
    if note_obj.is_pinned:
        flash('Note pinned!', 'success')
    else:
        flash('Note unpinned!', 'success')
    
    return redirect(url_for('dashboard'))

# Export note
@app.route('/note/<note_id>/export', methods=['GET', 'POST'])
@login_required
def export_note(note_id):
    note_obj = Note.get_by_id(note_id)
    
    if not note_obj:
        flash('Note not found.', 'danger')
        return redirect(url_for('dashboard'))
        
    # Check if user is owner or has shared access
    is_owner = note_obj.user_id == current_user.id
    is_shared = False
    
    if not is_owner:
        # Check if the note is shared with this user
        shared_notes = Note.get_shared_with_user(current_user.id)
        is_shared = any(note.id == note_id for note in shared_notes)
        
        if not is_shared:
            flash('Access denied.', 'danger')
            return redirect(url_for('dashboard'))
    
    form = ExportNoteForm()
    
    if form.validate_on_submit():
        try:
            export_format = request.form.get('format', 'txt')
            # export_format = "md"
            filename = request.form.get('filename', '')
            
            # Sanitize filename
            if not filename or filename.strip() == '':
                filename = note_obj.title.replace(' ', '_').lower()
            else:
                # Replace spaces with underscores and remove invalid characters
                filename = re.sub(r'[^\w\-\.]', '_', filename)
            
            # Default content (in case format is not recognized)
            content = ''
            mimetype = 'text/plain'
            extension = 'txt'
            
            # Make sure content is always defined first as fallback
            plain_content = re.sub(r'<[^>]+>', '', note_obj.content or '')
            print("HII",export_format)
            if export_format == 'txt':
                # Plain text export - strip HTML tags
                content = plain_content
                mimetype = 'text/plain'
                extension = 'txt'
            elif export_format == 'html':
                # HTML export - wrap in basic HTML document
                content = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{note_obj.title}</title>
    <style>
        body {{ 
            font-family: Arial, sans-serif; 
            line-height: 1.6; 
            max-width: 800px; 
            margin: 0 auto; 
            padding: 20px; 
        }}
        h1 {{ color: #333; margin-bottom: 10px; }}
        .metadata {{ 
            color: #666; 
            font-size: 0.9rem; 
            margin-bottom: 20px; 
            display: flex;
            justify-content: space-between;
        }}
        hr {{ 
            border: none; 
            border-top: 1px solid #eee; 
            margin: 20px 0; 
        }}
        .content {{ margin-top: 30px; }}
        .footer {{ 
            margin-top: 50px; 
            font-size: 0.8rem; 
            color: #999;
            text-align: center;
            padding-top: 20px;
            border-top: 1px solid #eee;
        }}
    </style>
</head>
<body>
    <h1>{note_obj.title}</h1>
    <div class="metadata">
        <span>Created: {note_obj.created_at.strftime('%Y-%m-%d') if note_obj.created_at else 'N/A'}</span>
        <span>Word count: {note_obj.get_word_count()}</span>
    </div>
    <hr>
    <div class="content">
        {note_obj.content or ''}
    </div>
    <div class="footer">
        Exported from Cloudbase Notepad on {datetime.now().strftime('%Y-%m-%d at %H:%M')}
    </div>
</body>
</html>"""
                mimetype = 'text/html'
                extension = 'html'
            elif export_format == 'md':
                # Markdown export - convert HTML to Markdown-like format
                content = f"""# {note_obj.title}

*Created: {note_obj.created_at.strftime('%Y-%m-%d') if note_obj.created_at else 'N/A'}*
*Last Updated: {note_obj.updated_at.strftime('%Y-%m-%d %H:%M') if note_obj.updated_at else 'N/A'}*
*Word count: {note_obj.get_word_count()}*

{plain_content}

---
Exported from Cloudbase Notepad on {datetime.now().strftime('%Y-%m-%d at %H:%M')}
"""
                mimetype = 'text/markdown'
                extension = 'md'
            elif export_format == 'pdf':
                # In a real application, this would use a PDF generation library
                # For this example, we'll return HTML with a message
                flash('PDF export is not implemented in this demo version.', 'warning')
                return redirect(url_for('note', note_id=note_id))
            else:
                # Fallback for unknown formats
                content = plain_content
                flash(f'Unknown format "{export_format}". Exporting as plain text instead.', 'warning')
            
            # Create a file-like object in memory
            buffer = io.BytesIO()
            buffer.write(content.encode('utf-8'))
            buffer.seek(0)
            
            # Generate filename
            download_filename = f"{filename}.{extension}"
            
            # Create response with additional security headers for HTML files
            response = send_file(
                buffer,
                mimetype=mimetype,
                as_attachment=True,
                download_name=download_filename
            )
            
            # Add security headers for HTML files
            if extension == 'html':
                # Use application/octet-stream to force download as binary
                response.headers['Content-Type'] = 'application/octet-stream' 
                
                # Ensure correct filename extension
                response.headers['Content-Disposition'] = f'attachment; filename="{download_filename}"'
                
                # Don't add nosniff header as it can cause MIME confusion
                # response.headers['X-Content-Type-Options'] = 'nosniff'
            
            return response
        except Exception as e:
            # Log the error and show a user-friendly message
            app.logger.error(f"Export error: {str(e)}")
            flash('An error occurred while exporting your note. Please try again later.', 'danger')
            return redirect(url_for('note', note_id=note_id))
    
    return render_template('export_note.html', form=form, note=note_obj)

# Share note
@app.route('/note/<note_id>/share', methods=['GET', 'POST'])
@login_required
def share_note(note_id):
    note_obj = Note.get_by_id(note_id)
    
    if not note_obj or note_obj.user_id != current_user.id:
        flash('Note not found or access denied.', 'danger')
        return redirect(url_for('dashboard'))
    
    form = ShareNoteForm()
    
    # Get users this note is already shared with
    shared_with = note_obj.get_shared_users()
    
    if form.validate_on_submit():
        username = form.username.data
        user_to_share_with = User.get_by_username(username)
        
        if user_to_share_with.id == current_user.id:
            flash('You cannot share a note with yourself.', 'danger')
        elif note_obj.is_shared_with(user_to_share_with.id):
            flash(f'Note is already shared with {username}.', 'warning')
        else:
            # Share the note using Firebase
            if note_obj.share_with_user(user_to_share_with.id):
                flash(f'Note successfully shared with {username}.', 'success')
            else:
                flash(f'Failed to share note with {username}.', 'danger')
            return redirect(url_for('share_note', note_id=note_id))
    
    return render_template('share_note.html', form=form, note=note_obj, shared_with=shared_with)

# Unshare note
@app.route('/note/<note_id>/unshare/<user_id>', methods=['POST'])
@login_required
def unshare_note(note_id, user_id):
    note_obj = Note.get_by_id(note_id)
    
    if not note_obj or note_obj.user_id != current_user.id:
        flash('Note not found or access denied.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Unshare the note using Firebase
    if note_obj.unshare_with_user(user_id):
        flash('Note sharing revoked successfully.', 'success')
    else:
        flash('Failed to revoke note sharing.', 'danger')
    
    return redirect(url_for('share_note', note_id=note_id))

# Search route
@app.route('/search', methods=['GET', 'POST'])
@login_required
def search():
    search_form = SearchForm()
    results = []
    query = None
    tag_id = None
    date = None
    search_type = None
    
    if search_form.validate_on_submit():
        query = search_form.query.data
        tag_id = search_form.tag_id.data if search_form.tag_id.data != '0' else None
        date = search_form.date.data.strftime('%Y-%m-%d') if search_form.date.data else None
        search_type = request.form.get('search_type', 'all')
    elif request.args.get('query') or request.args.get('tag_id') or request.args.get('date'):
        # Handle GET parameters for search
        query = request.args.get('query')
        tag_id = request.args.get('tag_id') if request.args.get('tag_id') and request.args.get('tag_id') != '0' else None
        date = request.args.get('date')
        search_type = request.args.get('search_type', 'all')
        
        # Populate form with query parameters
        search_form.query.data = query
        search_form.tag_id.data = tag_id if tag_id else '0'
        if date:
            try:
                search_form.date.data = datetime.strptime(date, '%Y-%m-%d')
            except ValueError:
                date = None
    
    if query or tag_id or date:
        # Get all user notes and filter them
        all_notes = Note.get_by_user_id(current_user.id)
        
        # Filter based on search type
        if query:
            query = query.lower()
            
            if search_type == 'title':
                # Search only in titles
                results = [note for note in all_notes if query in note.title.lower()]
            elif search_type == 'content':
                # Search only in content
                results = [note for note in all_notes if note.content and query in note.content.lower()]
            else:
                # Search in both title and content (default)
                results = [note for note in all_notes 
                         if query in note.title.lower() or (note.content and query in note.content.lower())]
                
                # Prioritize title matches by sorting them first
                results.sort(key=lambda note: 0 if query in note.title.lower() else 1)
        else:
            results = all_notes
            
        # Filter by tag if specified
        if tag_id:
            tag_filtered = []
            for note in results:
                note_tags = note.get_tags()
                if any(tag.get('id') == tag_id for tag in note_tags):
                    tag_filtered.append(note)
            results = tag_filtered
            
        # Filter by date if specified
        if date:
            date_obj = datetime.strptime(date, '%Y-%m-%d')
            date_filtered = []
            for note in results:
                note_date = note.created_at
                if isinstance(note_date, str):
                    try:
                        note_date = datetime.strptime(note_date, '%Y-%m-%d %H:%M:%S')
                    except ValueError:
                        continue
                
                if (note_date.year == date_obj.year and 
                    note_date.month == date_obj.month and 
                    note_date.day == date_obj.day):
                    date_filtered.append(note)
            results = date_filtered
    
    # Pass search parameters to template
    search_params = {
        'query': query,
        'tag_id': tag_id,
        'date': date,
        'search_type': search_type
    }
    
    return render_template('dashboard.html', 
                          notes=results, 
                          search_form=search_form, 
                          search_params=search_params,
                          search_query=query)

# Tag management
@app.route('/tags', methods=['GET', 'POST'])
@login_required
def manage_tags():
    form = TagForm()
    
    if form.validate_on_submit():
        # Create the new tag in Firebase
        new_tag = Tag(
            name=form.name.data,
            color=form.color.data
        )
        new_tag.save()
        
        flash(f'Tag "{form.name.data}" created!', 'success')
        return redirect(url_for('manage_tags'))
    
    # Get all tags from Firebase
    all_tags = Tag.get_all()
    
    # We'll implement tag stats later
    tag_stats = {}
    
    return render_template('manage_tags.html', form=form, tags=all_tags, tag_stats=tag_stats)

@app.route('/tag/<tag_id>/delete', methods=['POST'])
@login_required
def delete_tag(tag_id):
    # Find tag in Firebase
    all_tags = Tag.get_all()
    tag_to_delete = None
    for tag in all_tags:
        if tag.id == tag_id:
            tag_to_delete = tag
            break
    
    if tag_to_delete:
        # Delete from Firebase
        tag_to_delete.delete()
        flash(f'Tag "{tag_to_delete.name}" deleted!', 'success')
    else:
        flash('Tag not found.', 'danger')
    
    return redirect(url_for('manage_tags'))

# Template management
@app.route('/templates', methods=['GET', 'POST'])
@login_required
def manage_templates():
    form = TemplateForm()
    
    if form.validate_on_submit():
        # Create new template in Firebase
        new_template = Template(
            name=form.name.data,
            content=form.content.data,
            description=form.description.data
        )
        new_template.save()
        
        flash(f'Template "{form.name.data}" created!', 'success')
        return redirect(url_for('manage_templates'))
    
    # Get all templates from Firebase
    all_templates = Template.get_all()
    
    return render_template('manage_templates.html', form=form, templates=all_templates)

@app.route('/template/<template_id>/delete', methods=['POST'])
@login_required
def delete_template(template_id):
    # Find template in Firebase
    all_templates = Template.get_all()
    template_to_delete = None
    for template in all_templates:
        if template.id == template_id:
            template_to_delete = template
            break
    
    if template_to_delete:
        # Delete from Firebase
        template_to_delete.delete()
        flash(f'Template "{template_to_delete.name}" deleted!', 'success')
    else:
        flash('Template not found.', 'danger')
    
    return redirect(url_for('manage_templates'))

# Shared notes
@app.route('/shared')
@login_required
def shared_notes_view():
    # Get notes shared with the current user using Firebase
    shared_user_notes = Note.get_shared_with_user(current_user.id)
    
    # Add owner information to each note
    for note in shared_user_notes:
        owner = User.get_by_id(note.user_id)
        note.owner = owner
        
        # Ensure updated_at is timezone-naive if it exists
        if note.updated_at and note.updated_at.tzinfo is not None:
            note.updated_at = note.updated_at.replace(tzinfo=None)
    
    shared_notes_count = len(shared_user_notes)
    now = datetime.now()  # This is timezone-naive
    return render_template('shared_notes.html', notes=shared_user_notes, shared_notes_count=shared_notes_count, now=now)

# Test error page route (for development purposes)
@app.route('/test-error')
def test_error():
    return render_template('error.html',
                         title='Connection Error',
                         message='Unable to connect to the note service. Please check your internet connection and try again.',
                         icon='fa-wifi',
                         action_url=url_for('dashboard'),
                         action_text='Try Again')

# Error Handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template('error.html', 
                          title='Page Not Found',
                          message='The page you were looking for does not exist.',
                          icon='fa-map-signs'), 404

@app.errorhandler(403)
def forbidden(e):
    return render_template('error.html', 
                          title='Access Denied',
                          message='You do not have permission to access this resource.',
                          icon='fa-lock'), 403

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('error.html', 
                          title='Server Error',
                          message='An unexpected error occurred. Please try again later.',
                          icon='fa-exclamation-triangle'), 500

@app.errorhandler(Exception)
def handle_exception(e):
    # Pass through HTTP errors
    if isinstance(e, HTTPException):
        return e

    # Log the error
    app.logger.error(f"Unhandled exception: {str(e)}")
    
    # Render a custom error page
    return render_template('error.html',
                          title='Unexpected Error',
                          message='Something went wrong. Please try again later.',
                          icon='fa-exclamation-circle'), 500

# Edit note route - just an alias for note with a given ID
@app.route('/note/<note_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_note(note_id):
    return note(note_id)

# View note route - an alias for accessing a note read-only
@app.route('/note/<note_id>/view')
@login_required
def view_note(note_id):
    note_obj = Note.get_by_id(note_id)
    
    if not note_obj:
        flash('Note not found.', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check if the user is the owner or the note is shared with them
    is_owner = note_obj.user_id == current_user.id
    is_shared = False
    
    if not is_owner:
        # Check if the note is shared with this user
        shared_notes = Note.get_shared_with_user(current_user.id)
        is_shared = any(note.id == note_id for note in shared_notes)
        
        if not is_shared:
            flash('Access denied.', 'danger')
            return redirect(url_for('dashboard'))
    
    # Get the owner information
    owner = User.get_by_id(note_obj.user_id)
    
    return render_template('view_note.html', 
                         note=note_obj, 
                         is_owner=is_owner, 
                         is_shared=is_shared,
                         owner=owner)

# Password reset request route
@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = PasswordResetForm()
    
    if form.validate_on_submit():
        email = form.email.data
        user = User.get_by_email(email)
        
        if user:
            # Generate a token
            token = generate_password_hash(user.email + str(datetime.now()))
            # In a real app, you'd store this token in the database with an expiry
            
            # Here you would send an email with the reset link
            # For now, we'll simulate by flashing a message with the link
            reset_url = url_for('reset_password_confirm', token=token, _external=True)
            flash(f'Password reset link has been sent to your email. For demo purposes: {reset_url}', 'success')
        else:
            # Don't reveal if a user exists or not for security
            flash('If an account with that email exists, a password reset link has been sent.', 'info')
            
        return redirect(url_for('login'))
        
    return render_template('reset_password.html', form=form)

# Password reset confirmation route
@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password_confirm(token):
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    # In a real app, you'd validate the token from the database
    # For demo, we'll just accept any token
    
    form = PasswordResetConfirmForm()
    
    if form.validate_on_submit():
        # In a real app, you'd get the user associated with this token
        # For this demo, we'll just flash a success message
        flash('Your password has been reset successfully! You can now log in with your new password.', 'success')
        return redirect(url_for('login'))
    
    return render_template('reset_password_confirm.html', form=form, token=token)
