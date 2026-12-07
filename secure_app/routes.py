"""Route definitions for the secure SQL Injection Training Platform."""

from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from secure_app import db, limiter
from secure_app.models import User, Module, Lesson, Progress, Exercise, QuizAttempt, QuizQuestion
from secure_app.forms import RegistrationForm, LoginForm


def register_routes(app):
    """Register all application routes."""
    
    # Main routes (public)
    @app.route('/')
    @app.route('/home')
    @limiter.exempt
    def home():
        """Landing page."""
        modules = Module.query.filter_by(is_public=True).order_by(Module.order).all()
        return render_template('home.html', modules=modules)

    @app.route('/about')
    @limiter.exempt
    def about():
        """About page."""
        return render_template('about.html')

    # Authentication routes
    auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

    @auth_bp.route('/register', methods=['GET', 'POST'])
    @limiter.limit('5 per hour')
    def register():
        """User registration."""
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))

        form = RegistrationForm()
        if form.validate_on_submit():
            user = User(
                username=form.username.data,
                email=form.email.data
            )
            user.password = form.password.data

            db.session.add(user)
            db.session.commit()

            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('auth.login'))

        return render_template('auth/register.html', form=form)

    @auth_bp.route('/login', methods=['GET', 'POST'])
    @limiter.limit('10 per minute')
    def login():
        """User login."""
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))

        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(username=form.username.data).first()

            if user and user.verify_password(form.password.data):
                if not user.is_active:
                    flash('Account has been deactivated.', 'danger')
                    return render_template('auth/login.html', form=form)

                login_user(user, remember=form.remember.data)
                user.last_login = db.func.now()
                db.session.commit()

                flash('Welcome back!', 'success')
                return redirect(url_for('dashboard.index'))

            flash('Invalid username or password.', 'danger')

        return render_template('auth/login.html', form=form)

    @auth_bp.route('/logout')
    @login_required
    @limiter.exempt
    def logout():
        """User logout."""
        logout_user()
        flash('You have been logged out.', 'info')
        return redirect(url_for('auth.login'))

    # Dashboard routes
    dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

    @dashboard_bp.route('/')
    @login_required
    @limiter.exempt
    def index():
        """User dashboard."""
        modules = Module.query.filter_by(is_public=True).order_by(Module.order).all()

        module_progress = []
        for module in modules:
            total_lessons = len(module.lessons)
            completed = Progress.query.filter_by(
                user_id=current_user.id
            ).join(Lesson).filter(Lesson.module_id == module.id).count()
            percentage = int((completed / total_lessons) * 100) if total_lessons > 0 else 0
            module_progress.append({
                'module': module,
                'completed': completed,
                'total': total_lessons,
                'percentage': percentage
            })

        return render_template('dashboard/index.html', module_progress=module_progress)

    @dashboard_bp.route('/module/<int:module_id>')
    @login_required
    @limiter.exempt
    def view_module(module_id):
        """View module details."""
        module = Module.query.get_or_404(module_id)
        lessons = Lesson.query.filter_by(module_id=module_id).order_by(Lesson.order).all()

        lesson_progress = []
        for lesson in lessons:
            progress = Progress.query.filter_by(
                user_id=current_user.id,
                lesson_id=lesson.id
            ).first()
            lesson_progress.append({
                'lesson': lesson,
                'completed': progress is not None
            })

        return render_template('dashboard/module.html', module=module, lessons=lesson_progress)

    @dashboard_bp.route('/lesson/<int:lesson_id>')
    @login_required
    @limiter.exempt
    def view_lesson(lesson_id):
        """View lesson content."""
        lesson = Lesson.query.get_or_404(lesson_id)
        exercises = Exercise.query.filter_by(lesson_id=lesson_id).order_by(Exercise.order).all()

        return render_template('dashboard/lesson.html', lesson=lesson, exercises=exercises)

    @dashboard_bp.route('/exercise/<int:exercise_id>')
    @login_required
    @limiter.exempt
    def view_exercise(exercise_id):
        """View and complete exercise."""
        exercise = Exercise.query.get_or_404(exercise_id)
        lesson = Lesson.query.get(exercise.lesson_id)
        questions = QuizQuestion.query.filter_by(exercise_id=exercise_id).all()
        
        if exercise.type == 'quiz':
            return render_template('dashboard/quiz.html', exercise=exercise, questions=questions, lesson=lesson)

        # For simulation or other exercise types
        return render_template('dashboard/simulation.html', exercise=exercise, lesson=lesson)

    @dashboard_bp.route('/submit-quiz', methods=['POST'])
    @login_required
    @limiter.limit('20 per hour')
    def submit_quiz():
        """Submit quiz answers and record score."""
        exercise_id = request.form.get('exercise_id')
        exercise = Exercise.query.get_or_404(exercise_id)

        questions = QuizQuestion.query.filter_by(exercise_id=exercise_id).all()
        answers = {}
        score = 0

        for question in questions:
            answer = request.form.get(f'question_{question.id}')
            if answer:
                answer_idx = int(answer)
                answers[question.id] = answer_idx
                if question.check_answer(answer_idx):
                    score += 1

        # Calculate percentage
        percentage = int((score / len(questions)) * 100) if questions else 0

        # Record attempt
        attempt = QuizAttempt(
            user_id=current_user.id,
            exercise_id=exercise_id,
            score=percentage,
            answers=answers
        )
        db.session.add(attempt)

        # Mark lesson as completed if passed
        if percentage >= 70:
            lesson = Lesson.query.get(exercise.lesson_id)
            progress = Progress.query.filter_by(
                user_id=current_user.id,
                lesson_id=lesson.id
            ).first()
            if not progress:
                progress = Progress(
                    user_id=current_user.id,
                    lesson_id=lesson.id,
                    completed_at=db.func.now()
                )
                db.session.add(progress)

        db.session.commit()

        flash(f'Quiz completed! Score: {percentage}%', 'success')
        return redirect(url_for('dashboard.view_lesson', lesson_id=exercise.lesson_id))

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)


# Import forms after models to avoid circular import
from secure_app.forms import RegistrationForm, LoginForm
