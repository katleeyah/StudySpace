
from datetime import datetime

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
from app.models import Course, TimetableEntry


timetable_bp = Blueprint("timetable", __name__)


DAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]


def get_user_courses():
    return Course.query.filter_by(
        user_id=current_user.id
    ).order_by(Course.course_code.asc()).all()


def get_user_timetable_entry(entry_id):
    return TimetableEntry.query.join(Course).filter(
        TimetableEntry.id == entry_id,
        Course.user_id == current_user.id
    ).first_or_404()


def arrange_overlapping_classes(entries):
    """
    Arrange overlapping classes side by side.
    """

    for entry in entries:
        entry.grid_left = 0
        entry.grid_width = 100
        entry.has_clash = False

    if not entries:
        return

    sorted_entries = sorted(
        entries,
        key=lambda entry: (
            entry.start_time,
            entry.end_time
        )
    )

    groups = []
    current_group = []
    group_end = None

    for entry in sorted_entries:

        if not current_group:
            current_group = [entry]
            group_end = entry.end_time
            continue

        if entry.start_time < group_end:
            current_group.append(entry)

            if entry.end_time > group_end:
                group_end = entry.end_time

        else:
            groups.append(current_group)
            current_group = [entry]
            group_end = entry.end_time

    if current_group:
        groups.append(current_group)

    for group in groups:

        columns = []
        assigned_entries = []

        for entry in group:

            assigned_column = None

            for column_index, column_end in enumerate(columns):
                if entry.start_time >= column_end:
                    assigned_column = column_index
                    break

            if assigned_column is None:
                assigned_column = len(columns)
                columns.append(entry.end_time)
            else:
                columns[assigned_column] = entry.end_time

            assigned_entries.append(
                (entry, assigned_column)
            )

        total_columns = len(columns)
        column_width = 100 / total_columns

        for entry, column_index in assigned_entries:

            entry.grid_left = column_index * column_width
            entry.grid_width = column_width

            entry.has_clash = any(
                other.id != entry.id
                and entry.start_time < other.end_time
                and entry.end_time > other.start_time
                for other in group
            )


@timetable_bp.route("/timetable")
@login_required
def timetable_view():

    entries = TimetableEntry.query.join(Course).filter(
        Course.user_id == current_user.id
    ).order_by(
        TimetableEntry.start_time.asc()
    ).all()

    weekly_timetable = {
        day: [
            entry for entry in entries
            if entry.day_of_week == day
        ]
        for day in DAYS
    }

    for day in DAYS:
        arrange_overlapping_classes(
            weekly_timetable[day]
        )

    return render_template(
        "timetable.html",
        weekly_timetable=weekly_timetable,
        days=DAYS
    )


@timetable_bp.route("/timetable/add", methods=["GET", "POST"])
@login_required
def add_timetable_entry():

    courses = get_user_courses()

    if not courses:
        flash(
            "Please add a course before creating a timetable entry.",
            "error"
        )
        return redirect(url_for("courses.courses_view"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        course_id = request.form.get("course_id", "").strip()
        day_of_week = request.form.get("day_of_week", "").strip()
        start_time_input = request.form.get("start_time", "").strip()
        end_time_input = request.form.get("end_time", "").strip()
        venue = request.form.get("venue", "").strip()

        try:
            course_id = int(course_id)
        except (ValueError, TypeError):
            course_id = None

        course = Course.query.filter_by(
            id=course_id,
            user_id=current_user.id
        ).first() if course_id else None

        if not title or not course or not day_of_week:
            flash("Please complete all required fields.", "error")
            return redirect(url_for("timetable.add_timetable_entry"))

        if day_of_week not in DAYS:
            flash("Please select a valid day.", "error")
            return redirect(url_for("timetable.add_timetable_entry"))

        try:
            start_time = datetime.strptime(
                start_time_input,
                "%H:%M"
            ).time()

            end_time = datetime.strptime(
                end_time_input,
                "%H:%M"
            ).time()

        except ValueError:
            flash("Please enter valid class times.", "error")
            return redirect(url_for("timetable.add_timetable_entry"))

        if start_time >= end_time:
            flash("The ending time must be after the starting time.", "error")
            return redirect(url_for("timetable.add_timetable_entry"))

        new_entry = TimetableEntry(
            course_id=course.id,
            title=title,
            day_of_week=day_of_week,
            start_time=start_time,
            end_time=end_time,
            venue=venue or None
        )

        db.session.add(new_entry)
        db.session.commit()

        flash("Class added to your timetable successfully!", "success")

        return redirect(url_for("timetable.timetable_view"))

    return render_template(
        "timetable_form.html",
        courses=courses,
        days=DAYS,
        entry=None,
        page_title="Add Class"
    )


@timetable_bp.route(
    "/timetable/<int:entry_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_timetable_entry(entry_id):

    entry = get_user_timetable_entry(entry_id)
    courses = get_user_courses()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        course_id = request.form.get("course_id", "").strip()
        day_of_week = request.form.get("day_of_week", "").strip()
        start_time_input = request.form.get("start_time", "").strip()
        end_time_input = request.form.get("end_time", "").strip()
        venue = request.form.get("venue", "").strip()

        try:
            course_id = int(course_id)
        except (ValueError, TypeError):
            course_id = None

        course = Course.query.filter_by(
            id=course_id,
            user_id=current_user.id
        ).first() if course_id else None

        if not title or not course or day_of_week not in DAYS:
            flash("Please provide valid class details.", "error")
            return redirect(
                url_for("timetable.edit_timetable_entry", entry_id=entry.id)
            )

        try:
            start_time = datetime.strptime(
                start_time_input,
                "%H:%M"
            ).time()

            end_time = datetime.strptime(
                end_time_input,
                "%H:%M"
            ).time()

        except ValueError:
            flash("Please enter valid class times.", "error")
            return redirect(
                url_for("timetable.edit_timetable_entry", entry_id=entry.id)
            )

        if start_time >= end_time:
            flash("The ending time must be after the starting time.", "error")
            return redirect(
                url_for("timetable.edit_timetable_entry", entry_id=entry.id)
            )

        entry.course_id = course.id
        entry.title = title
        entry.day_of_week = day_of_week
        entry.start_time = start_time
        entry.end_time = end_time
        entry.venue = venue or None

        db.session.commit()

        flash("Timetable entry updated successfully!", "success")

        return redirect(url_for("timetable.timetable_view"))

    return render_template(
        "timetable_form.html",
        courses=courses,
        days=DAYS,
        entry=entry,
        page_title="Edit Class"
    )


@timetable_bp.route(
    "/timetable/<int:entry_id>/delete",
    methods=["POST"]
)
@login_required
def delete_timetable_entry(entry_id):

    entry = get_user_timetable_entry(entry_id)

    db.session.delete(entry)
    db.session.commit()

    flash("Class removed from your timetable.", "success")

    return redirect(url_for("timetable.timetable_view"))
