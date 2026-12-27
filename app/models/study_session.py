
from datetime import datetime, timezone

from app import db


class StudySession(db.Model):
    __tablename__ = "study_sessions"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    course_id = db.Column(
        db.Integer,
        db.ForeignKey("courses.id"),
        nullable=False
    )

    title = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    start_at = db.Column(
        db.DateTime,
        nullable=False
    )

    end_at = db.Column(
        db.DateTime,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="Scheduled"
    )

    is_completed = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    # Records when the student actually starts studying.
    started_at = db.Column(
        db.DateTime,
        nullable=True
    )

    # Records when the student ends studying.
    ended_at = db.Column(
        db.DateTime,
        nullable=True
    )

    # Stores the actual time studied, in seconds.
    actual_duration_seconds = db.Column(
        db.Integer,
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    course = db.relationship(
        "Course",
        backref=db.backref(
            "study_sessions",
            lazy=True,
            cascade="all, delete-orphan"
        )
    )

    def __repr__(self):
        return f"<StudySession {self.title}>"
