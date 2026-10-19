from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Integer,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ProductionAllocation(Base):
    __tablename__ = "production_allocations"

    __table_args__ = (
        CheckConstraint(
            "quantity_planned > 0",
            name="ck_production_allocations_quantity_positive",
        ),
        UniqueConstraint(
            "production_order_id",
            "machine_id",
            name="uq_production_allocations_order_machine",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    production_order_id: Mapped[int] = mapped_column(
        ForeignKey("production_orders.id"),
        nullable=False,
    )

    machine_id: Mapped[int] = mapped_column(
        ForeignKey("machines.id"),
        nullable=False,
    )

    quantity_planned: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )