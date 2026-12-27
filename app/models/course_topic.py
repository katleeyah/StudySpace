
from app import db


class CourseTopic(db.Model):
    __tablename__ = "course_topics"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    course_id = db.Column(
        db.Integer,
        db.ForeignKey("courses.id"),
        nullable=False
    )

    topic_title = db.Column(
        db.String(200),
        nullable=False
    )

    topic_description = db.Column(
        db.Text,
        nullable=True
    )

    is_completed = db.Column(
        db.Boolean,
        default=False,
        nullable=False
    )

    course = db.relationship(
        "Course",
        back_populates="topics"
    )

    def __repr__(self):
        return f"<CourseTopic {self.topic_title}>"
