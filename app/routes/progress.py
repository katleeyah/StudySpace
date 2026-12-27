
from datetime import datetime, timedelta

from flask import Blueprint, render_template
from flask_login import login_required, current_user

from app.models import Course, Assignment, StudySession


progress = Blueprint("progress", __name__)


@progress.route("/progress")
@login_required
def progress_view():

    courses = Course.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Course.course_code.asc()
    ).all()

    assignments = Assignment.query.join(Course).filter(
        Course.user_id == current_user.id
    ).all()

    total_assignments = len(assignments)

    completed_assignments = sum(
        1 for assignment in assignments
        if assignment.status == "Completed"
    )

    pending_assignments = sum(
        1 for assignment in assignments
        if assignment.status == "Pending"
    )

    in_progress_assignments = sum(
        1 for assignment in assignments
        if assignment.status == "In Progress"
    )

    assignment_completion_rate = 0

    if total_assignments > 0:
        assignment_completion_rate = round(
            completed_assignments / total_assignments * 100
        )

    sessions = StudySession.query.join(Course).filter(
        Course.user_id == current_user.id
    ).all()

    total_sessions = len(sessions)

    completed_sessions = [
        session for session in sessions
        if session.is_completed
    ]

    total_completed_sessions = len(completed_sessions)

    total_study_minutes = sum(
        session.actual_duration_seconds or 0
        for session in completed_sessions
    ) // 60

    now = datetime.now()

    today_start = now.replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0
    )

    week_start = today_start - timedelta(
        days=today_start.weekday()
    )

    next_week_start = week_start + timedelta(days=7)

    weekly_sessions = [
        session for session in sessions
        if week_start <= session.start_at < next_week_start
    ]

    weekly_completed_sessions = [
        session for session in weekly_sessions
        if session.is_completed
    ]

    weekly_study_minutes = sum(
        session.actual_duration_seconds or 0
        for session in weekly_completed_sessions
    ) // 60

    weekly_completion_rate = 0

    if weekly_sessions:
        weekly_completion_rate = round(
            len(weekly_completed_sessions)
            / len(weekly_sessions) * 100
        )

    course_progress = []

    for course in courses:

        course_assignments = course.assignments

        course_total = len(course_assignments)

        course_completed = sum(
            1 for assignment in course_assignments
            if assignment.status == "Completed"
        )

        course_rate = 0

        if course_total > 0:
            course_rate = round(
                course_completed / course_total * 100
            )

        course_progress.append({
            "course": course,
            "total": course_total,
            "completed": course_completed,
            "rate": course_rate
        })

    return render_template(
        "progress.html",
        total_assignments=total_assignments,
        completed_assignments=completed_assignments,
        pending_assignments=pending_assignments,
        in_progress_assignments=in_progress_assignments,
        assignment_completion_rate=assignment_completion_rate,
        total_sessions=total_sessions,
        total_completed_sessions=total_completed_sessions,
        total_study_minutes=total_study_minutes,
        weekly_study_minutes=weekly_study_minutes,
        weekly_completion_rate=weekly_completion_rate,
        weekly_total_sessions=len(weekly_sessions),
        weekly_completed_sessions=len(weekly_completed_sessions),
        course_progress=course_progress
    )
