
import calendar
from datetime import date, datetime

from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user

from app.models import Course, Assignment, StudySession


calendar_bp = Blueprint("calendar", __name__)


@calendar_bp.route("/calendar")
@login_required
def calendar_view():

    today = date.today()

    month_input = request.args.get("month", "").strip()

    try:
        if month_input:
            selected_date = datetime.strptime(
                month_input,
                "%Y-%m"
            ).date()
        else:
            selected_date = today

    except ValueError:
        return redirect(url_for("calendar.calendar_view"))

    year = selected_date.year
    month = selected_date.month

    first_day = date(year, month, 1)

    last_day_number = calendar.monthrange(year, month)[1]
    last_day = date(year, month, last_day_number)

    month_start = datetime(year, month, 1)

    if month == 12:
        next_month_start = datetime(year + 1, 1, 1)
    else:
        next_month_start = datetime(year, month + 1, 1)

    assignments = Assignment.query.join(Course).filter(
        Course.user_id == current_user.id,
        Assignment.due_date >= month_start,
        Assignment.due_date < next_month_start
    ).order_by(Assignment.due_date.asc()).all()

    study_sessions = StudySession.query.join(Course).filter(
        Course.user_id == current_user.id,
        StudySession.start_at >= month_start,
        StudySession.start_at < next_month_start
    ).order_by(StudySession.start_at.asc()).all()

    previous_year = year
    previous_month = month - 1

    if previous_month == 0:
        previous_month = 12
        previous_year -= 1

    next_year = year
    next_month = month + 1

    if next_month == 13:
        next_month = 1
        next_year += 1

    calendar_data = calendar.Calendar(
        firstweekday=0
    ).monthdatescalendar(year, month)

    return render_template(
        "calendar.html",
        today=today,
        selected_date=selected_date,
        month_name=calendar.month_name[month],
        year=year,
        calendar_data=calendar_data,
        assignments=assignments,
        study_sessions=study_sessions,
        previous_month=f"{previous_year}-{previous_month:02d}",
        next_month=f"{next_year}-{next_month:02d}",
        first_day=first_day,
        last_day=last_day
    )
