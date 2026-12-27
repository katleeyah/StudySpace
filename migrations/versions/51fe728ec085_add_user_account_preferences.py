
"""Add user account preferences

Revision ID: 51fe728ec085
Revises: 9fa9e2cc82f5
Create Date: 2026-12-27 22:42:07.753482

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '51fe728ec085'
down_revision = '9fa9e2cc82f5'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                'theme',
                sa.String(length=20),
                nullable=False,
                server_default=sa.text("'light'")
            )
        )

        batch_op.add_column(
            sa.Column(
                'notifications_enabled',
                sa.Boolean(),
                nullable=False,
                server_default=sa.text('1')
            )
        )

        batch_op.add_column(
            sa.Column(
                'reminders_enabled',
                sa.Boolean(),
                nullable=False,
                server_default=sa.text('1')
            )
        )


def downgrade():
    with op.batch_alter_table('users', schema=None) as batch_op:
        batch_op.drop_column('reminders_enabled')
        batch_op.drop_column('notifications_enabled')
        batch_op.drop_column('theme')
