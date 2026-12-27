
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
from app.models import Course, CourseLecturer, CourseTopic


courses = Blueprint("courses", __name__)


@courses.route("/courses")
@login_required
def course_list():

    user_courses = Course.query.filter_by(
        user_id=current_user.id
    ).order_by(Course.course_code.asc()).all()

    return render_template(
        "courses.html",
        courses=user_courses
    )


@courses.route("/courses/add", methods=["GET", "POST"])
@login_required
def add_course():

    if request.method == "POST":

        course_code = request.form.get(
            "course_code", ""
        ).strip().upper()

        course_title = request.form.get(
            "course_title", ""
        ).strip()

        credit_units_input = request.form.get(
            "credit_units", ""
        ).strip()

        lecturer_names = [
            name.strip()
            for name in request.form.getlist("lecturer_names")
            if name.strip()
        ]

        topic_titles = [
            title.strip()
            for title in request.form.getlist("topic_titles")
            if title.strip()
        ]

        if not course_code or not course_title or not credit_units_input:
            flash("Please complete all required fields.", "error")
            return render_template("course_form.html", course=None)

        try:
            credit_units = int(credit_units_input)

            if credit_units < 1 or credit_units > 10:
                raise ValueError

        except ValueError:
            flash(
                "Credit units must be a number between 1 and 10.",
                "error"
            )
            return render_template("course_form.html", course=None)

        new_course = Course(
            user_id=current_user.id,
            course_code=course_code,
            course_title=course_title,
            credit_units=credit_units
        )

        for name in lecturer_names:
            new_course.lecturers.append(
                CourseLecturer(lecturer_name=name)
            )

        for title in topic_titles:
            new_course.topics.append(
                CourseTopic(topic_title=title)
            )

        db.session.add(new_course)
        db.session.commit()

        flash("Course added successfully!", "success")

        return redirect(url_for("courses.course_list"))

    return render_template("course_form.html", course=None)


@courses.route(
    "/courses/<int:course_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_course(course_id):

    course = Course.query.filter_by(
        id=course_id,
        user_id=current_user.id
    ).first_or_404()

    if request.method == "POST":

        course_code = request.form.get(
            "course_code", ""
        ).strip().upper()

        course_title = request.form.get(
            "course_title", ""
        ).strip()

        credit_units_input = request.form.get(
            "credit_units", ""
        ).strip()

        lecturer_names = [
            name.strip()
            for name in request.form.getlist("lecturer_names")
            if name.strip()
        ]

        topic_titles = [
            title.strip()
            for title in request.form.getlist("topic_titles")
            if title.strip()
        ]

        if not course_code or not course_title or not credit_units_input:
            flash("Please complete all required fields.", "error")
            return render_template("course_form.html", course=course)

        try:
            credit_units = int(credit_units_input)

            if credit_units < 1 or credit_units > 10:
                raise ValueError

        except ValueError:
            flash(
                "Credit units must be a number between 1 and 10.",
                "error"
            )
            return render_template("course_form.html", course=course)

        course.course_code = course_code
        course.course_title = course_title
        course.credit_units = credit_units

        course.lecturers.clear()

        for name in lecturer_names:
            course.lecturers.append(
                CourseLecturer(lecturer_name=name)
            )

        existing_topics = {
            topic.topic_title.strip().casefold(): topic
            for topic in course.topics
        }

        updated_topics = []
        used_topic_ids = set()

        for title in topic_titles:

            topic_key = title.casefold()
            existing_topic = existing_topics.get(topic_key)

            if existing_topic and existing_topic.id not in used_topic_ids:
                existing_topic.topic_title = title
                updated_topics.append(existing_topic)
                used_topic_ids.add(existing_topic.id)

            else:
                updated_topics.append(
                    CourseTopic(topic_title=title)
                )

        course.topics = updated_topics

        db.session.commit()

        flash("Course updated successfully!", "success")

        return redirect(url_for("courses.course_list"))

    return render_template("course_form.html", course=course)


@courses.route(
    "/courses/<int:course_id>/topics/<int:topic_id>/toggle",
    methods=["POST"]
)
@login_required
def toggle_topic(course_id, topic_id):

    course = Course.query.filter_by(
        id=course_id,
        user_id=current_user.id
    ).first_or_404()

    topic = CourseTopic.query.filter_by(
        id=topic_id,
        course_id=course.id
    ).first_or_404()

    topic.is_completed = not topic.is_completed

    db.session.commit()

    flash(
        "Topic progress updated successfully.",
        "success"
    )

    return redirect(url_for("courses.course_list"))


@courses.route(
    "/courses/<int:course_id>/delete",
    methods=["POST"]
)
@login_required
def delete_course(course_id):

    course = Course.query.filter_by(
        id=course_id,
        user_id=current_user.id
    ).first_or_404()

    db.session.delete(course)
    db.session.commit()

    flash("Course deleted successfully.", "success")

    return redirect(url_for("courses.course_list"))
