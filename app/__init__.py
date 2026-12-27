
from datetime import datetime, timedelta

from flask import Flask, render_template

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager, current_user
from flask_wtf.csrf import CSRFProtect

from config import Config


db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()


from app.models import (
    User,
    Course,
    Assignment,
    StudySession,
    Notification
)


@login_manager.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None


def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"

    from app.routes.auth import auth
    from app.routes.courses import courses
    from app.routes.assignments import assignments
    from app.routes.study_planner import study_planner
    from app.routes.calendar import calendar_bp
    from app.routes.timetable import timetable_bp
    from app.routes.notifications import notifications_bp
    from app.routes.progress import progress
    from app.routes.notes import notes

    app.register_blueprint(auth)
    app.register_blueprint(courses)
    app.register_blueprint(assignments)
    app.register_blueprint(study_planner)
    app.register_blueprint(calendar_bp)
    app.register_blueprint(timetable_bp)
    app.register_blueprint(notifications_bp)
    app.register_blueprint(progress)
    app.register_blueprint(notes)

    @app.route("/")
    def landing():

        total_courses = 0
        pending_assignments = 0
        completed_tasks = 0
        study_sessions = 0
        upcoming_assignments = []
        today_sessions = []

        weekly_completed_sessions = 0
        weekly_total_sessions = 0
        weekly_study_minutes = 0
        weekly_completion_rate = 0

        now = datetime.now()

        today_start = now.replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0
        )

        tomorrow_start = today_start + timedelta(days=1)

        week_start = today_start - timedelta(
            days=today_start.weekday()
        )

        next_week_start = week_start + timedelta(days=7)

        if current_user.is_authenticated:

            total_courses = Course.query.filter_by(
                user_id=current_user.id
            ).count()

            pending_assignments = Assignment.query.join(Course).filter(
                Course.user_id == current_user.id,
                Assignment.status == "Pending"
            ).count()

            completed_tasks = Assignment.query.join(Course).filter(
                Course.user_id == current_user.id,
                Assignment.status == "Completed"
            ).count()

            study_sessions = StudySession.query.join(Course).filter(
                Course.user_id == current_user.id,
                StudySession.is_completed.is_(True)
            ).count()

            upcoming_assignments = Assignment.query.join(Course).filter(
                Course.user_id == current_user.id,
                Assignment.status != "Completed",
                Assignment.due_date >= now
            ).order_by(
                Assignment.due_date.asc()
            ).limit(5).all()

            today_sessions = StudySession.query.join(Course).filter(
                Course.user_id == current_user.id,
                StudySession.start_at >= today_start,
                StudySession.start_at < tomorrow_start
            ).order_by(
                StudySession.start_at.asc()
            ).all()

            weekly_sessions = StudySession.query.join(Course).filter(
                Course.user_id == current_user.id,
                StudySession.start_at >= week_start,
                StudySession.start_at < next_week_start
            ).all()

            weekly_total_sessions = len(weekly_sessions)

            weekly_completed_sessions = sum(
                1 for session in weekly_sessions
                if session.is_completed
            )

            weekly_study_minutes = sum(
                session.actual_duration_seconds or 0
                for session in weekly_sessions
                if session.is_completed
            ) // 60

            if weekly_total_sessions > 0:
                weekly_completion_rate = round(
                    (
                        weekly_completed_sessions
                        / weekly_total_sessions
                    ) * 100
                )

        return render_template(
            "landing.html",
            total_courses=total_courses,
            pending_assignments=pending_assignments,
            study_sessions=study_sessions,
            completed_tasks=completed_tasks,
            upcoming_assignments=upcoming_assignments,
            today_sessions=today_sessions,
            weekly_completed_sessions=weekly_completed_sessions,
            weekly_total_sessions=weekly_total_sessions,
            weekly_study_minutes=weekly_study_minutes,
            weekly_completion_rate=weekly_completion_rate
        )

    return app
