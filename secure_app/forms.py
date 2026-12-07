"""Form definitions for the secure application."""

from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, TextAreaField, SubmitField, SelectField, IntegerField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, NumberRange
from secure_app.models import User


class RegistrationForm(FlaskForm):
    """User registration form."""

    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=64),
    ])
    email = StringField('Email', validators=[
        DataRequired(),
        Email(),
        Length(max=120)
    ])
    password = PasswordField('Password', validators=[
        DataRequired(),
        Length(min=8, max=128)
    ])
    password_confirm = PasswordField('Confirm Password', validators=[
        DataRequired(),
        EqualTo('password', message='Passwords must match.')
    ])
    submit = SubmitField('Register')

    def validate_username(self, username):
        """Check if username is already taken."""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Username already taken. Please choose a different one.')

    def validate_email(self, email):
        """Check if email is already registered."""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email already registered. Please use a different one or log in.')


class LoginForm(FlaskForm):
    """User login form."""

    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Log In')


class QuizForm(FlaskForm):
    """Dynamic quiz form."""

    # Answers will be added dynamically
    submit = SubmitField('Submit Answers')


class SimulationForm(FlaskForm):
    """SQL Injection simulation form."""

    payload = TextAreaField('Test Payload', validators=[
        Length(max=500, message='Payload too long. Keep it under 500 characters.')
    ])
    submit = SubmitField('Test Injection')


class CodeReviewForm(FlaskForm):
    """Code review exercise form."""

    solution = TextAreaField('Your Secure Solution', validators=[
        DataRequired(),
        Length(min=10, message='Please provide a more detailed solution.')
    ])
    submit = SubmitField('Submit Solution')


class UserProfileForm(FlaskForm):
    """User profile update form."""

    username = StringField('Username', validators=[
        DataRequired(),
        Length(min=3, max=64)
    ])
    email = StringField('Email', validators=[
        DataRequired(),
        Email(),
        Length(max=120)
    ])
    current_password = PasswordField('Current Password', validators=[
        DataRequired(),
        Length(min=8, max=128)
    ])
    new_password = PasswordField('New Password (optional)', validators=[
        Length(min=8, max=128)
    ])
    new_password_confirm = PasswordField('Confirm New Password', validators=[
        EqualTo('new_password', message='Passwords must match.')
    ])
    submit = SubmitField('Update Profile')

    def __init__(self, user, *args, **kwargs):
        """Initialize form with current user."""
        super().__init__(*args, **kwargs)
        self.user = user

    def validate_username(self, username):
        """Check if username is already taken by another user."""
        if username.data != self.user.username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('Username already taken. Please choose a different one.')

    def validate_email(self, email):
        """Check if email is already registered by another user."""
        if email.data != self.user.email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('Email already registered. Please use a different one.')

    def validate_current_password(self, current_password):
        """Verify current password."""
        if not self.user.verify_password(current_password.data):
            raise ValidationError('Current password is incorrect.')


class ChangePasswordForm(FlaskForm):
    """Form for changing password."""

    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[
        DataRequired(),
        Length(min=8, max=128)
    ])
    new_password_confirm = PasswordField('Confirm New Password', validators=[
        DataRequired(),
        EqualTo('new_password', message='Passwords must match.')
    ])
    submit = SubmitField('Change Password')
