
from app import db


class CourseLecturer(db.Model):
    __tablename__ = "course_lecturers"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    course_id = db.Column(
        db.Integer,
        db.ForeignKey("courses.id"),
        nullable=False
    )

    lecturer_name = db.Column(
        db.String(120),
        nullable=False
    )

    course = db.relationship(
        "Course",
        back_populates="lecturers"
    )

    def __repr__(self):
        return f"<CourseLecturer {self.lecturer_name}>"
