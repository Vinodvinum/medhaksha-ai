"""Add curriculum governance tables for versioning and audit logs

Revision ID: 8f1c2a7d4b33
Revises: 5b0b8b6f0f7d
Create Date: 2026-04-07 00:15:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8f1c2a7d4b33'
down_revision: Union[str, None] = '5b0b8b6f0f7d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'curriculum_versions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('version', sa.String(length=50), nullable=False),
        sa.Column('checksum', sa.String(length=64), nullable=False),
        sa.Column('payload_json', sa.JSON(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.Column('activated_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('version'),
    )
    op.create_index(op.f('ix_curriculum_versions_id'), 'curriculum_versions', ['id'], unique=False)
    op.create_index(op.f('ix_curriculum_versions_version'), 'curriculum_versions', ['version'], unique=True)

    op.create_table(
        'curriculum_import_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('version_id', sa.Integer(), nullable=True),
        sa.Column('action', sa.String(length=30), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('actor', sa.String(length=255), nullable=True),
        sa.Column('message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
        sa.ForeignKeyConstraint(['version_id'], ['curriculum_versions.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_curriculum_import_logs_id'), 'curriculum_import_logs', ['id'], unique=False)
    op.create_index(op.f('ix_curriculum_import_logs_version_id'), 'curriculum_import_logs', ['version_id'], unique=False)
    op.create_index(op.f('ix_curriculum_import_logs_action'), 'curriculum_import_logs', ['action'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_curriculum_import_logs_action'), table_name='curriculum_import_logs')
    op.drop_index(op.f('ix_curriculum_import_logs_version_id'), table_name='curriculum_import_logs')
    op.drop_index(op.f('ix_curriculum_import_logs_id'), table_name='curriculum_import_logs')
    op.drop_table('curriculum_import_logs')

    op.drop_index(op.f('ix_curriculum_versions_version'), table_name='curriculum_versions')
    op.drop_index(op.f('ix_curriculum_versions_id'), table_name='curriculum_versions')
    op.drop_table('curriculum_versions')
