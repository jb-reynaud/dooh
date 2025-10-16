"""Move order field from campaigns to campaign_dooh association

Revision ID: 002
Revises: 001
Create Date: 2025-10-16 21:10:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade():
    # Add order column to campaign_dooh association table
    op.add_column('campaign_dooh', sa.Column('order', sa.Integer(), nullable=False, server_default='0'))

    # Remove order column from campaigns table
    op.drop_column('campaigns', 'order')


def downgrade():
    # Add order column back to campaigns table
    op.add_column('campaigns', sa.Column('order', sa.Integer(), nullable=False, server_default='0'))

    # Remove order column from campaign_dooh association table
    op.drop_column('campaign_dooh', 'order')
