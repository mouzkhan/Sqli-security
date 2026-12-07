"""Database models for the secure SQL Injection Training Platform."""

from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from secure_app import db


class User(UserMixin, db.Model):
    """User model with secure password hashing."""

    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='user', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login = db.Column(db.DateTime, nullable=True)
    is_active = db.Column(db.Boolean, default=True)

    # Relationships
    progress = db.relationship('Progress', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    quiz_attempts = db.relationship('QuizAttempt', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def __init__(self, **kwargs):
        """Initialize user with hashed password."""
        super().__init__(**kwargs)
        if 'password' in kwargs:
            self.password = kwargs['password']

    @property
    def password(self):
        """Password property (raise error on direct access)."""
        raise AttributeError('Password is not a readable attribute')

    @password.setter
    def password(self, plaintext):
        """Hash and store the password."""
        self.password_hash = generate_password_hash(plaintext, method='pbkdf2:sha256:310000', salt_length=16)

    def verify_password(self, plaintext):
        """Verify password against hash."""
        return check_password_hash(self.password_hash, plaintext)

    def get_id(self):
        """Return user ID for Flask-Login."""
        return str(self.id)

    def __repr__(self):
        """String representation."""
        return f'<User {self.username}>'


class Module(db.Model):
    """Learning module (SQL Injection Fundamentals, Auth Bypass, etc.)."""

    __tablename__ = 'modules'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    order = db.Column(db.Integer, default=0, nullable=False)
    is_public = db.Column(db.Boolean, default=True)

    # Relationships
    lessons = db.relationship('Lesson', backref='module', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        """String representation."""
        return f'<Module {self.title}>'

    def get_next_lesson(self):
        """Get the next lesson in the module."""
        return Lesson.query.filter_by(module_id=self.id).order_by(Lesson.order).first()


class Lesson(db.Model):
    """Individual lesson within a module."""

    __tablename__ = 'lessons'

    id = db.Column(db.Integer, primary_key=True)
    module_id = db.Column(db.Integer, db.ForeignKey('modules.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    order = db.Column(db.Integer, default=0, nullable=False)
    estimated_time = db.Column(db.Integer, default=10)  # minutes

    # Relationships
    exercises = db.relationship('Exercise', backref='lesson', lazy=True, cascade='all, delete-orphan')
    progress = db.relationship('Progress', backref='lesson', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        """String representation."""
        return f'<Lesson {self.title}>'

    def get_completed_percentage(self, user_id):
        """Get completion percentage for a user."""
        exercise_count = len(self.exercises)
        if exercise_count == 0:
            return 0
        completed = Exercise.query.join(QuizAttempt).filter(
            Exercise.lesson_id == self.id,
            QuizAttempt.user_id == user_id,
            QuizAttempt.score >= 70
        ).distinct().count()
        return int((completed / exercise_count) * 100)


class Exercise(db.Model):
    """Practice exercise or knowledge check."""

    __tablename__ = 'exercises'

    TYPES = {
        'simulation': 'Safe SQLi Simulation',
        'quiz': 'Multiple Choice Quiz',
        'theory': 'Theory Question',
        'code_review': 'Code Review Exercise'
    }

    id = db.Column(db.Integer, primary_key=True)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lessons.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(20), nullable=False)
    order = db.Column(db.Integer, default=0, nullable=False)

    # Relationships
    quiz_questions = db.relationship('QuizQuestion', backref='exercise', lazy=True, cascade='all, delete-orphan')
    attempts = db.relationship('QuizAttempt', backref='exercise', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        """String representation."""
        return f'<Exercise {self.title}>'

    def get_user_score(self, user_id):
        """Get user's best score for this exercise."""
        attempt = QuizAttempt.query.filter_by(
            exercise_id=self.id,
            user_id=user_id
        ).order_by(QuizAttempt.score.desc()).first()
        return attempt.score if attempt else None


class QuizQuestion(db.Model):
    """Quiz question for knowledge checks."""

    __tablename__ = 'quiz_questions'

    id = db.Column(db.Integer, primary_key=True)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.id'), nullable=False)
    question = db.Column(db.Text, nullable=False)
    options = db.Column(db.JSON, nullable=False)  # List of options
    correct_answer = db.Column(db.Integer, nullable=False)  # Index of correct option
    explanation = db.Column(db.Text, nullable=True)

    def __repr__(self):
        """String representation."""
        return f'<QuizQuestion {self.id}>'

    def check_answer(self, answer_index):
        """Check if answer is correct."""
        return answer_index == self.correct_answer


class QuizAttempt(db.Model):
    """User's quiz attempt record."""

    __tablename__ = 'quiz_attempts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    exercise_id = db.Column(db.Integer, db.ForeignKey('exercises.id'), nullable=False)
    score = db.Column(db.Integer, nullable=False)  # Percentage
    answers = db.Column(db.JSON, nullable=False)  # {question_id: answer_index}
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        """String representation."""
        return f'<QuizAttempt user={self.user_id} exercise={self.exercise_id} score={self.score}%>'


class Progress(db.Model):
    """User's learning progress tracking."""

    __tablename__ = 'progress'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    lesson_id = db.Column(db.Integer, db.ForeignKey('lessons.id'), nullable=False)
    completed_at = db.Column(db.DateTime, nullable=True)
    notes = db.Column(db.Text, nullable=True)

    def __repr__(self):
        """String representation."""
        return f'<Progress user={self.user_id} lesson={self.lesson_id}>'


def init_models():
    """Initialize database with default modules and lessons."""
    from secure_app import db

    # Create default modules
    modules_data = [
        {
            'title': 'SQL Injection Fundamentals',
            'description': 'Learn the basics of SQL injection vulnerabilities and how to identify them.',
            'order': 1
        },
        {
            'title': 'Authentication Bypass',
            'description': 'Understand how SQL injection can be used to bypass authentication mechanisms.',
            'order': 2
        },
        {
            'title': 'Union-Based Injection',
            'description': 'Learn to extract data using UNION SELECT statements.',
            'order': 3
        },
        {
            'title': 'Blind SQL Injection',
            'description': 'Extract data without visible database responses.',
            'order': 4
        },
        {
            'title': 'Advanced Injection Techniques',
            'description': 'Time-based injection, error-based extraction, and more.',
            'order': 5
        },
        {
            'title': 'Secure Coding Practices',
            'description': 'Learn how to prevent SQL injection in your applications.',
            'order': 6
        }
    ]

    for mod_data in modules_data:
        module = Module(**mod_data)
        db.session.add(module)

    db.session.commit()
    return Module.query.all()
