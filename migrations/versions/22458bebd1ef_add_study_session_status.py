
"""Add study session status

Revision ID: 22458bebd1ef
Revises: 823509e4ba92
"""

from alembic import op
import sqlalchemy as sa


revision = "22458bebd1ef"
down_revision = "823509e4ba92"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("study_sessions") as batch_op:
        batch_op.add_column(
            sa.Column(
                "status",
                sa.String(length=20),
                nullable=False,
                server_default="Scheduled"
            )
        )


def downgrade():
    with op.batch_alter_table("study_sessions") as batch_op:
        batch_op.drop_column("status")
