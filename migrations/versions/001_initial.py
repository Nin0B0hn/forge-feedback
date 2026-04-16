# SPDX-FileCopyrightText: 2026 VelocityAdapt Konsortium
# SPDX-License-Identifier: EUPL-1.2
#
# This file is part of velocityadapt-feedback, released under the
# European Union Public Licence 1.2 (EUPL-1.2). See LICENSE.txt in
# the project root for the full licence text.

"""Initial schema for velocityadapt-feedback.

Revision ID: 001_initial
Revises:     None
Create Date: 2026-04-15

Creates the ``feedback_tickets`` table with indexes on status, type and
author_id. No foreign keys to application tables — host apps can add
them in a follow-up migration if desired.
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "feedback_tickets",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("project_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("author_id", postgresql.UUID(as_uuid=True), nullable=False),
        # User input
        sa.Column("type", sa.String(20), nullable=False,
                  comment="bug, suggestion, question"),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("screenshot_url", sa.Text, nullable=True),
        # Classification
        sa.Column("category", sa.String(50), nullable=True),
        sa.Column("priority", sa.String(20), server_default="medium",
                  nullable=False),
        sa.Column("tags", postgresql.ARRAY(sa.Text), nullable=True),
        sa.Column("affected_component", sa.String(100), nullable=True),
        sa.Column("reproduction_steps", sa.Text, nullable=True),
        # Status
        sa.Column("status", sa.String(20), server_default="new",
                  nullable=False),
        sa.Column("resolution_note", sa.Text, nullable=True),
        sa.Column("resolved_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        # Timestamps
        sa.Column("created_at", sa.DateTime(timezone=True),
                  server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True),
                  server_default=sa.text("now()"), nullable=False),
    )
    op.create_index("idx_feedback_tickets_status", "feedback_tickets", ["status"])
    op.create_index("idx_feedback_tickets_type", "feedback_tickets", ["type"])
    op.create_index("idx_feedback_tickets_author", "feedback_tickets", ["author_id"])


def downgrade() -> None:
    op.drop_table("feedback_tickets")
