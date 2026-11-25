"""Update production records unique constraint.

Revision ID: cf0bd9446efe
Revises: 4c8e77e996a4
"""

from typing import Sequence, Union

from alembic import op


revision: str = "cf0bd9446efe"
down_revision: Union[str, None] = "4c8e77e996a4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint(
        "uq_production_records_machine_date",
        "production_records",
        type_="unique",
    )

    op.create_unique_constraint(
        "uq_production_records_order_machine_date",
        "production_records",
        [
            "production_order_id",
            "machine_id",
            "production_date",
        ],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_production_records_order_machine_date",
        "production_records",
        type_="unique",
    )

    op.create_unique_constraint(
        "uq_production_records_machine_date",
        "production_records",
        [
            "machine_id",
            "production_date",
        ],
    )