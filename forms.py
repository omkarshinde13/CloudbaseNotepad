from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, TextAreaField, SubmitField, SearchField, BooleanField, SelectField, SelectMultipleField, HiddenField, DateField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError, Optional
from models import User, Tag, Template
import firebase_db

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[
        DataRequired(), 
        Length(min=3, max=20)
    ])
    email = StringField('Email', validators=[
        DataRequired(), 
        Email()
    ])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=6)
    ])
    confirm_password = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password')
    ])
    submit = SubmitField('Register')
    
    def validate_username(self, username):
        user = User.get_by_username(username.data)
        if user:
            raise ValidationError('That username is already taken. Please choose a different one.')

class NoteForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    content = TextAreaField('Content', validators=[DataRequired()])
    tags = SelectMultipleField('Tags', coerce=str, validators=[Optional()])
    is_pinned = BooleanField('Pin this note', default=False)
    template_id = HiddenField()
    submit = SubmitField('Save')
    
    def __init__(self, *args, **kwargs):
        super(NoteForm, self).__init__(*args, **kwargs)
        # Populate tags dynamically
        tags_list = Tag.get_all()
        self.tags.choices = [(tag.id, tag.name) for tag in tags_list]

class TagForm(FlaskForm):
    name = StringField('Tag Name', validators=[DataRequired(), Length(min=1, max=30)])
    color = StringField('Color (Hex Code)', default="#5446f3", validators=[DataRequired(), Length(min=4, max=7)])
    submit = SubmitField('Save Tag')

class TemplateForm(FlaskForm):
    name = StringField('Template Name', validators=[DataRequired(), Length(min=1, max=50)])
    content = TextAreaField('Template Content', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[Optional()])
    submit = SubmitField('Save Template')

class ShareNoteForm(FlaskForm):
    username = StringField('Username to share with', validators=[DataRequired()])
    submit = SubmitField('Share')
    
    def validate_username(self, username):
        user = User.get_by_username(username.data)
        if not user:
            raise ValidationError('User not found. Please check the username and try again.')

class ExportNoteForm(FlaskForm):
    # We don't need this anymore since we're handling the form field manually in the template
    # for better custom styling
    format = HiddenField('Format')
    submit = SubmitField('Export')
    
class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[
        DataRequired(),
        Length(min=6, message='Password must be at least 6 characters')
    ])
    confirm_password = PasswordField('Confirm New Password', validators=[
        DataRequired(),
        EqualTo('new_password', message='Passwords must match')
    ])
    submit = SubmitField('Change Password')

class SearchForm(FlaskForm):
    query = SearchField('Search Notes')
    tag_id = SelectField('Filter by Tag', validators=[Optional()], coerce=str)
    date = DateField('Filter by Date', validators=[Optional()])
    submit = SubmitField('Search')
    
    def __init__(self, *args, **kwargs):
        super(SearchForm, self).__init__(*args, **kwargs)
        # Add empty choice for tag filter
        tag_choices = [('0', 'All Tags')]
        # Add all tags
        tags_list = Tag.get_all()
        for tag in tags_list:
            tag_choices.append((tag.id, tag.name))
        self.tag_id.choices = tag_choices
        
class TwoFactorSetupForm(FlaskForm):
    enable = BooleanField('Enable Two-Factor Authentication', default=False)
    submit = SubmitField('Save Settings')
    
class TwoFactorVerifyForm(FlaskForm):
    code = StringField('Verification Code', validators=[
        DataRequired(),
        Length(min=6, max=6, message='Verification code must be 6 digits')
    ])
    submit = SubmitField('Verify')

class PasswordResetForm(FlaskForm):
    email = StringField('Email',
                        validators=[DataRequired(), Email()])
    submit = SubmitField('Send Reset Link')

class PasswordResetConfirmForm(FlaskForm):
    password = PasswordField('New Password',
                             validators=[DataRequired(), Length(min=8)])
    confirm_password = PasswordField('Confirm New Password',
                                     validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Reset Password')
