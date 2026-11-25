import pandas as pd
import pytest

from app.services.silver.production_allocations_silver import (
    ProductionAllocationsSilverService,
)


def test_valid_allocations():

    orders_df = pd.DataFrame([
        {
            "order_code": "OP-001",
            "quantity_planned": 1000,
        }
    ])

    machines_df = pd.DataFrame([
        {"machine_code": "TIP-M-001"},
        {"machine_code": "TIP-M-002"},
    ])

    allocations_df = pd.DataFrame([
        {
            "order_code": "OP-001",
            "machine_code": "TIP-M-001",
            "quantity_planned": 600,
        },
        {
            "order_code": "OP-001",
            "machine_code": "TIP-M-002",
            "quantity_planned": 400,
        },
    ])

    service = ProductionAllocationsSilverService()

    result = service.process(
        allocations_df,
        orders_df,
        machines_df,
    )

    assert len(result) == 2
    assert result["quantity_planned"].sum() == 1000


def test_rejects_incomplete_allocations():

    orders_df = pd.DataFrame([
        {
            "order_code": "OP-001",
            "quantity_planned": 1000,
        }
    ])

    machines_df = pd.DataFrame([
        {"machine_code": "TIP-M-001"},
        {"machine_code": "TIP-M-002"},
    ])

    allocations_df = pd.DataFrame([
        {
            "order_code": "OP-001",
            "machine_code": "TIP-M-001",
            "quantity_planned": 600,
        },
        {
            "order_code": "OP-001",
            "machine_code": "TIP-M-002",
            "quantity_planned": 300,
        },
    ])

    service = ProductionAllocationsSilverService()

    with pytest.raises(ValueError, match="DATA QUALITY FAILED"):
        service.process(
            allocations_df,
            orders_df,
            machines_df,
        )