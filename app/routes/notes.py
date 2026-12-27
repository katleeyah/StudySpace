
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from app import db
from app.models import Note, Course


notes = Blueprint("notes", __name__)


@notes.route("/notes")
@login_required
def note_list():

    search_query = request.args.get("search", "").strip()
    selected_course = request.args.get("course", "").strip()

    notes_query = Note.query.filter_by(
        user_id=current_user.id
    )

    if search_query:
        notes_query = notes_query.filter(
            db.or_(
                Note.title.ilike(f"%{search_query}%"),
                Note.content.ilike(f"%{search_query}%")
            )
        )

    if selected_course.isdigit():
        notes_query = notes_query.filter_by(
            course_id=int(selected_course)
        )

    all_notes = notes_query.order_by(
        Note.updated_at.desc()
    ).all()

    courses = Course.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Course.course_code.asc()
    ).all()

    return render_template(
        "notes.html",
        notes=all_notes,
        courses=courses,
        search_query=search_query,
        selected_course=selected_course
    )


@notes.route("/notes/add", methods=["GET", "POST"])
@login_required
def add_note():

    courses = Course.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Course.course_code.asc()
    ).all()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        course_id = request.form.get("course_id", "").strip()

        if not title or not content:
            flash("Please provide both a title and note content.", "error")

            return render_template(
                "note_form.html",
                note=None,
                courses=courses
            )

        selected_course = None

        if course_id:
            if not course_id.isdigit():
                flash("Please select a valid course.", "error")

                return render_template(
                    "note_form.html",
                    note=None,
                    courses=courses
                )

            selected_course = Course.query.filter_by(
                id=int(course_id),
                user_id=current_user.id
            ).first()

            if not selected_course:
                flash("The selected course was not found.", "error")

                return render_template(
                    "note_form.html",
                    note=None,
                    courses=courses
                )

        new_note = Note(
            user_id=current_user.id,
            course_id=selected_course.id if selected_course else None,
            title=title,
            content=content
        )

        db.session.add(new_note)
        db.session.commit()

        flash("Your note was saved successfully!", "success")

        return redirect(url_for("notes.note_list"))

    return render_template(
        "note_form.html",
        note=None,
        courses=courses
    )


@notes.route("/notes/edit/<int:note_id>", methods=["GET", "POST"])
@login_required
def edit_note(note_id):

    note = Note.query.filter_by(
        id=note_id,
        user_id=current_user.id
    ).first_or_404()

    courses = Course.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Course.course_code.asc()
    ).all()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        content = request.form.get("content", "").strip()
        course_id = request.form.get("course_id", "").strip()

        if not title or not content:
            flash("Please provide both a title and note content.", "error")

            return render_template(
                "note_form.html",
                note=note,
                courses=courses
            )

        selected_course = None

        if course_id:
            if not course_id.isdigit():
                flash("Please select a valid course.", "error")

                return render_template(
                    "note_form.html",
                    note=note,
                    courses=courses
                )

            selected_course = Course.query.filter_by(
                id=int(course_id),
                user_id=current_user.id
            ).first()

            if not selected_course:
                flash("The selected course was not found.", "error")

                return render_template(
                    "note_form.html",
                    note=note,
                    courses=courses
                )

        note.title = title
        note.content = content
        note.course_id = selected_course.id if selected_course else None

        db.session.commit()

        flash("Your note was updated successfully!", "success")

        return redirect(url_for("notes.note_list"))

    return render_template(
        "note_form.html",
        note=note,
        courses=courses
    )


@notes.route("/notes/delete/<int:note_id>", methods=["POST"])
@login_required
def delete_note(note_id):

    note = Note.query.filter_by(
        id=note_id,
        user_id=current_user.id
    ).first_or_404()

    db.session.delete(note)
    db.session.commit()

    flash("Your note was deleted successfully!", "success")

    return redirect(url_for("notes.note_list"))
