
from datetime import datetime, timezone

from app import db


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    course_code = db.Column(
        db.String(30),
        nullable=False
    )

    course_title = db.Column(
        db.String(150),
        nullable=False
    )

    credit_units = db.Column(
        db.Integer,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    user = db.relationship(
        "User",
        backref=db.backref("courses", lazy=True)
    )

    lecturers = db.relationship(
        "CourseLecturer",
        back_populates="course",
        cascade="all, delete-orphan"
    )

    topics = db.relationship(
        "CourseTopic",
        back_populates="course",
        cascade="all, delete-orphan",
        order_by="CourseTopic.id"
    )

    def __repr__(self):
        return f"<Course {self.course_code}>"
