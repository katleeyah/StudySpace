
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required, current_user

from app import db
from app.models import StudySession, Course, Notification


study_planner = Blueprint("study_planner", __name__)

LAGOS_TIMEZONE = ZoneInfo("Africa/Lagos")


def get_local_now():
    """
    Return the current Nigerian time as a timezone-naive datetime.
    This keeps comparisons consistent with the existing database values.
    """
    return datetime.now(LAGOS_TIMEZONE).replace(tzinfo=None)


def get_user_courses():
    return Course.query.filter_by(
        user_id=current_user.id
    ).order_by(Course.course_code.asc()).all()


def get_user_session(session_id):
    return StudySession.query.join(Course).filter(
        StudySession.id == session_id,
        Course.user_id == current_user.id
    ).first_or_404()


def get_user_sessions():
    return StudySession.query.join(Course).filter(
        Course.user_id == current_user.id
    ).order_by(StudySession.start_at.asc()).all()


def create_session_notification(session, notification_type, title, message):

    unique_marker = f"[Study Session ID: {session.id}]"

    existing_notification = Notification.query.filter_by(
        user_id=current_user.id,
        notification_type=notification_type
    ).filter(
        Notification.message.contains(unique_marker)
    ).first()

    if existing_notification:
        return

    notification = Notification(
        user_id=current_user.id,
        title=title,
        message=f"{message} {unique_marker}",
        notification_type=notification_type
    )

    db.session.add(notification)

    flash(f"{title}: {message}", "notification")


def update_missed_sessions():

    now = get_local_now()

    missed_sessions = StudySession.query.join(Course).filter(
        Course.user_id == current_user.id,
        StudySession.status == "Scheduled",
        StudySession.started_at.is_(None),
        StudySession.end_at <= now
    ).all()

    for session in missed_sessions:

        session.status = "Missed"

        create_session_notification(
            session,
            "Study Session Missed",
            "Missed Study Session",
            (
                f"Your study session '{session.title}' "
                f"for {session.course.course_title} was missed."
            )
        )

    if missed_sessions:
        db.session.commit()


def check_study_session_reminders():

    now = get_local_now()
    reminder_limit = now + timedelta(hours=24)

    upcoming_sessions = StudySession.query.join(Course).filter(
        Course.user_id == current_user.id,
        StudySession.status == "Scheduled",
        StudySession.started_at.is_(None),
        StudySession.is_completed.is_(False),
        StudySession.start_at > now,
        StudySession.start_at <= reminder_limit
    ).all()

    for session in upcoming_sessions:

        create_session_notification(
            session,
            "Study Session Reminder",
            "Upcoming Study Session",
            (
                f"Your study session '{session.title}' "
                f"for {session.course.course_title} "
                f"starts within 24 hours."
            )
        )

    db.session.commit()


def get_study_reaction(actual_seconds, planned_seconds):

    if planned_seconds <= 0:
        return "Congrats. you did it"

    progress = actual_seconds / planned_seconds

    if progress >= 1:
        return "Congrats. you did it"

    if progress < 0.25:
        return "I can see you're aiming for a very low CGPA."

    if progress < 0.50:
        return "Lazy bum, why'd you stop?"

    if progress < 0.75:
        return "You're so close!"

    return "Toor!"


@study_planner.route("/study-planner")
@login_required
def session_list():

    update_missed_sessions()
    check_study_session_reminders()

    sessions = get_user_sessions()

    return render_template(
        "study_planner.html",
        sessions=sessions,
        now=get_local_now()
    )


@study_planner.route("/study-planner/add", methods=["GET", "POST"])
@login_required
def add_session():

    user_courses = get_user_courses()

    if not user_courses:
        flash(
            "Please add a course before scheduling a study session.",
            "error"
        )
        return redirect(url_for("courses.course_list"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        course_id_input = request.form.get("course_id", "").strip()
        start_input = request.form.get("start_at", "").strip()
        end_input = request.form.get("end_at", "").strip()

        try:
            course_id = int(course_id_input)

            course = Course.query.filter_by(
                id=course_id,
                user_id=current_user.id
            ).first()

            if course is None:
                raise ValueError

        except (ValueError, TypeError):
            flash("Please select a valid course.", "error")
            return render_template(
                "study_session_form.html",
                session=None,
                courses=user_courses
            )

        try:
            start_at = datetime.fromisoformat(start_input)
            end_at = datetime.fromisoformat(end_input)

        except (ValueError, TypeError):
            flash("Please enter valid session dates and times.", "error")
            return render_template(
                "study_session_form.html",
                session=None,
                courses=user_courses
            )

        if not title:
            flash("Please enter a study session title.", "error")
            return render_template(
                "study_session_form.html",
                session=None,
                courses=user_courses
            )

        if end_at <= start_at:
            flash(
                "The session end time must be after its start time.",
                "error"
            )
            return render_template(
                "study_session_form.html",
                session=None,
                courses=user_courses
            )

        new_session = StudySession(
            course_id=course.id,
            title=title,
            description=description,
            start_at=start_at,
            end_at=end_at,
            status="Scheduled",
            is_completed=False
        )

        db.session.add(new_session)
        db.session.commit()

        flash("Study session scheduled successfully!", "success")

        return redirect(url_for("study_planner.session_list"))

    return render_template(
        "study_session_form.html",
        session=None,
        courses=user_courses
    )


@study_planner.route(
    "/study-planner/<int:session_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_session(session_id):

    session = get_user_session(session_id)
    user_courses = get_user_courses()

    if session.started_at is not None or session.is_completed:
        flash(
            "A study session cannot be edited after it has started.",
            "error"
        )
        return redirect(url_for("study_planner.session_list"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        course_id_input = request.form.get("course_id", "").strip()
        start_input = request.form.get("start_at", "").strip()
        end_input = request.form.get("end_at", "").strip()

        try:
            course_id = int(course_id_input)

            course = Course.query.filter_by(
                id=course_id,
                user_id=current_user.id
            ).first()

            if course is None:
                raise ValueError

        except (ValueError, TypeError):
            flash("Please select a valid course.", "error")
            return render_template(
                "study_session_form.html",
                session=session,
                courses=user_courses
            )

        try:
            start_at = datetime.fromisoformat(start_input)
            end_at = datetime.fromisoformat(end_input)

        except (ValueError, TypeError):
            flash("Please enter valid session dates and times.", "error")
            return render_template(
                "study_session_form.html",
                session=session,
                courses=user_courses
            )

        if not title:
            flash("Please enter a study session title.", "error")
            return render_template(
                "study_session_form.html",
                session=session,
                courses=user_courses
            )

        if end_at <= start_at:
            flash(
                "The session end time must be after its start time.",
                "error"
            )
            return render_template(
                "study_session_form.html",
                session=session,
                courses=user_courses
            )

        session.course_id = course.id
        session.title = title
        session.description = description
        session.start_at = start_at
        session.end_at = end_at
        session.status = "Scheduled"

        db.session.commit()

        flash("Study session updated successfully!", "success")

        return redirect(url_for("study_planner.session_list"))

    return render_template(
        "study_session_form.html",
        session=session,
        courses=user_courses
    )


@study_planner.route(
    "/study-planner/<int:session_id>/start",
    methods=["POST"]
)
@login_required
def start_session(session_id):

    session = get_user_session(session_id)
    now = get_local_now()

    if session.is_completed:
        flash("This study session has already ended.", "error")

    elif session.started_at is not None:
        flash("This study session has already started.", "error")

    elif session.status == "Missed":
        flash("This study session has already been missed.", "error")

    elif now < session.start_at:
        formatted_time = session.start_at.strftime(
            "%d %B %Y at %I:%M %p"
        )

        flash(
            f"You cannot start this session yet. "
            f"It is scheduled to begin on {formatted_time}.",
            "error"
        )

    elif now >= session.end_at:
        session.status = "Missed"

        create_session_notification(
            session,
            "Study Session Missed",
            "Missed Study Session",
            (
                f"Your study session '{session.title}' "
                f"for {session.course.course_title} was missed."
            )
        )

        db.session.commit()

        flash(
            "This study session has passed its scheduled end time and is now missed.",
            "error"
        )

    else:
        session.started_at = now
        db.session.commit()

        flash("Your study timer has started. Good luck!", "success")

    return redirect(url_for("study_planner.session_list"))


@study_planner.route(
    "/study-planner/<int:session_id>/end",
    methods=["POST"]
)
@login_required
def end_session(session_id):

    session = get_user_session(session_id)

    if session.started_at is None:
        flash("You need to start the study session first.", "error")
        return redirect(url_for("study_planner.session_list"))

    if session.is_completed:
        flash("This study session has already ended.", "error")
        return redirect(url_for("study_planner.session_list"))

    ended_at = get_local_now()

    actual_seconds = max(
        0,
        int((ended_at - session.started_at).total_seconds())
    )

    planned_seconds = int(
        (session.end_at - session.start_at).total_seconds()
    )

    reaction = get_study_reaction(
        actual_seconds,
        planned_seconds
    )

    session.ended_at = ended_at
    session.actual_duration_seconds = actual_seconds
    session.is_completed = True
    session.status = "Completed"

    db.session.commit()

    flash(reaction, "success")

    return redirect(url_for("study_planner.session_list"))


@study_planner.route(
    "/study-planner/<int:session_id>/delete",
    methods=["POST"]
)
@login_required
def delete_session(session_id):

    session = get_user_session(session_id)

    db.session.delete(session)
    db.session.commit()

    flash("Study session deleted successfully.", "success")

    return redirect(url_for("study_planner.session_list"))
