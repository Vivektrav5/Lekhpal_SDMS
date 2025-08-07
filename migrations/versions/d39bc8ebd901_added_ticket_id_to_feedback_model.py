"""Added ticket_id to Feedback model

Revision ID: d39bc8ebd901
Revises: 
Create Date: 2025-08-06 14:28:29.295618
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'd39bc8ebd901'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    with op.batch_alter_table('feedback', schema=None) as batch_op:
        batch_op.add_column(sa.Column('ticket_id', sa.String(length=20), nullable=True))
        batch_op.add_column(sa.Column('subject', sa.String(length=200), nullable=True))
        batch_op.create_unique_constraint('uq_feedback_ticket_id', ['ticket_id'])  # ✅ Named constraint

def downgrade():
    with op.batch_alter_table('feedback', schema=None) as batch_op:
        batch_op.drop_constraint('uq_feedback_ticket_id', type_='unique')  # ✅ Match the constraint name above
        batch_op.drop_column('subject')
        batch_op.drop_column('ticket_id')
