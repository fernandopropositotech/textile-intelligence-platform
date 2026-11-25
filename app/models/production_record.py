from datetime import date

from sqlalchemy import (
    CheckConstraint,
    Date,
    ForeignKey,
    Integer,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class ProductionRecord(Base):
    __tablename__ = "production_records"

    __table_args__ = (
        CheckConstraint(
            "quantity_produced >= 0",
            name="ck_production_records_quantity_nonnegative",
        ),
        UniqueConstraint(
            "production_order_id",
            "machine_id",
            "production_date",
            name="uq_production_records_order_machine_date",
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

    production_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    quantity_produced: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )