
from datetime import datetime, timedelta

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
from app.models import Assignment, Course, Notification


assignments = Blueprint("assignments", __name__)


ALLOWED_PRIORITIES = ["Low", "Medium", "High"]

ALLOWED_STATUSES = ["Pending", "In Progress", "Completed"]


def get_user_courses():
    return Course.query.filter_by(
        user_id=current_user.id
    ).order_by(Course.course_code.asc()).all()


def get_user_assignment(assignment_id):
    return Assignment.query.join(Course).filter(
        Assignment.id == assignment_id,
        Course.user_id == current_user.id
    ).first_or_404()


def create_assignment_notification(assignment, notification_type, title, message):

    unique_marker = f"[Assignment ID: {assignment.id}]"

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

    # Send a temporary pop-up alert.
    flash(f"{title}: {message}", "notification")


def check_assignment_reminders():

    now = datetime.now()
    reminder_limit = now + timedelta(hours=24)

    active_assignments = Assignment.query.join(Course).filter(
        Course.user_id == current_user.id,
        Assignment.status != "Completed"
    ).all()

    for assignment in active_assignments:

        course_name = assignment.course.course_title

        if assignment.due_date < now:

            create_assignment_notification(
                assignment,
                "Assignment Overdue",
                "Assignment Overdue",
                (
                    f"Your assignment '{assignment.title}' "
                    f"for {course_name} is overdue."
                )
            )

        elif assignment.due_date <= reminder_limit:

            create_assignment_notification(
                assignment,
                "Assignment Reminder",
                "Upcoming Assignment Deadline",
                (
                    f"Your assignment '{assignment.title}' "
                    f"for {course_name} is due within 24 hours."
                )
            )

    db.session.commit()


@assignments.route("/assignments")
@login_required
def assignment_list():

    check_assignment_reminders()

    active_assignments = Assignment.query.join(Course).filter(
        Course.user_id == current_user.id,
        Assignment.status != "Completed"
    ).order_by(Assignment.due_date.asc()).all()

    completed_assignments = Assignment.query.join(Course).filter(
        Course.user_id == current_user.id,
        Assignment.status == "Completed"
    ).order_by(Assignment.due_date.desc()).all()

    return render_template(
        "assignments.html",
        assignments=active_assignments,
        completed_assignments=completed_assignments,
        now=datetime.now()
    )


@assignments.route("/assignments/add", methods=["GET", "POST"])
@login_required
def add_assignment():

    user_courses = get_user_courses()

    if not user_courses:
        flash(
            "Please add a course before creating an assignment.",
            "error"
        )
        return redirect(url_for("courses.course_list"))

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        course_id_input = request.form.get("course_id", "").strip()
        due_date_input = request.form.get("due_date", "").strip()
        priority = request.form.get("priority", "Medium")
        status = request.form.get("status", "Pending")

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
                "assignment_form.html",
                assignment=None,
                courses=user_courses
            )

        try:
            due_date = datetime.fromisoformat(due_date_input)
        except (ValueError, TypeError):
            flash("Please enter a valid due date and time.", "error")
            return render_template(
                "assignment_form.html",
                assignment=None,
                courses=user_courses
            )

        if not title:
            flash("Please enter an assignment title.", "error")
            return render_template(
                "assignment_form.html",
                assignment=None,
                courses=user_courses
            )

        if priority not in ALLOWED_PRIORITIES:
            flash("Please select a valid priority.", "error")
            return render_template(
                "assignment_form.html",
                assignment=None,
                courses=user_courses
            )

        if status not in ALLOWED_STATUSES:
            flash("Please select a valid status.", "error")
            return render_template(
                "assignment_form.html",
                assignment=None,
                courses=user_courses
            )

        new_assignment = Assignment(
            course_id=course.id,
            title=title,
            description=description,
            due_date=due_date,
            priority=priority,
            status=status
        )

        db.session.add(new_assignment)
        db.session.commit()

        flash("Assignment added successfully!", "success")

        return redirect(url_for("assignments.assignment_list"))

    return render_template(
        "assignment_form.html",
        assignment=None,
        courses=user_courses
    )


@assignments.route(
    "/assignments/<int:assignment_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_assignment(assignment_id):

    assignment = get_user_assignment(assignment_id)
    user_courses = get_user_courses()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        course_id_input = request.form.get("course_id", "").strip()
        due_date_input = request.form.get("due_date", "").strip()
        priority = request.form.get("priority", "Medium")
        status = request.form.get("status", "Pending")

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
                "assignment_form.html",
                assignment=assignment,
                courses=user_courses
            )

        try:
            due_date = datetime.fromisoformat(due_date_input)
        except (ValueError, TypeError):
            flash("Please enter a valid due date and time.", "error")
            return render_template(
                "assignment_form.html",
                assignment=assignment,
                courses=user_courses
            )

        if not title:
            flash("Please enter an assignment title.", "error")
            return render_template(
                "assignment_form.html",
                assignment=assignment,
                courses=user_courses
            )

        if priority not in ALLOWED_PRIORITIES:
            flash("Please select a valid priority.", "error")
            return render_template(
                "assignment_form.html",
                assignment=assignment,
                courses=user_courses
            )

        if status not in ALLOWED_STATUSES:
            flash("Please select a valid status.", "error")
            return render_template(
                "assignment_form.html",
                assignment=assignment,
                courses=user_courses
            )

        assignment.course_id = course.id
        assignment.title = title
        assignment.description = description
        assignment.due_date = due_date
        assignment.priority = priority
        assignment.status = status

        db.session.commit()

        flash("Assignment updated successfully!", "success")

        return redirect(url_for("assignments.assignment_list"))

    return render_template(
        "assignment_form.html",
        assignment=assignment,
        courses=user_courses
    )


@assignments.route(
    "/assignments/<int:assignment_id>/delete",
    methods=["POST"]
)
@login_required
def delete_assignment(assignment_id):

    assignment = get_user_assignment(assignment_id)

    db.session.delete(assignment)
    db.session.commit()

    flash("Assignment deleted successfully.", "success")

    return redirect(url_for("assignments.assignment_list"))
