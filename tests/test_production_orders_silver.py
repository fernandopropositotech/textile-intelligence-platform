import pandas as pd

from app.services.silver.production_orders_silver import (
    ProductionOrdersSilverService,
)


def test_removes_invalid_orders():

    products_df = pd.DataFrame([
        {"product_code": "TIP-ART-0001"},
        {"product_code": "TIP-ART-0002"},
    ])

    orders_df = pd.DataFrame([
        {
            "order_code": "OP-001",
            "product_code": "TIP-ART-0001",
            "quantity_planned": 100,
            "start_date": "2025-01-01",
            "due_date": "2025-01-10",
            "status": "Planned",
        },
        {
            "order_code": "OP-002",
            "product_code": "TIP-ART-9999",
            "quantity_planned": 200,
            "start_date": "2025-01-01",
            "due_date": "2025-01-10",
            "status": "Planned",
        },
        {
            "order_code": "OP-003",
            "product_code": "TIP-ART-0002",
            "quantity_planned": -50,
            "start_date": "2025-01-01",
            "due_date": "2025-01-10",
            "status": "Planned",
        },
        {
            "order_code": "OP-004",
            "product_code": "TIP-ART-0002",
            "quantity_planned": 100,
            "start_date": "2025-02-10",
            "due_date": "2025-02-01",
            "status": "Planned",
        },
    ])

    service = ProductionOrdersSilverService()

    silver_df = service.process(orders_df, products_df)

    assert len(silver_df) == 1
    assert silver_df.iloc[0]["order_code"] == "OP-001"


def test_normalizes_and_deduplicates_orders():

    products_df = pd.DataFrame([
        {"product_code": "TIP-ART-0001"},
    ])

    orders_df = pd.DataFrame([
        {
            "order_code": "op-001",
            "product_code": "tip-art-0001",
            "quantity_planned": 100,
            "start_date": "2025-01-01",
            "due_date": "2025-01-10",
            "status": "Planned",
        },
        {
            "order_code": " OP-001 ",
            "product_code": "TIP-ART-0001",
            "quantity_planned": 100,
            "start_date": "2025-01-01",
            "due_date": "2025-01-10",
            "status": "Planned",
        },
    ])

    service = ProductionOrdersSilverService()

    silver_df = service.process(orders_df, products_df)

    assert len(silver_df) == 1
    assert silver_df.iloc[0]["order_code"] == "OP-001"
    assert silver_df.iloc[0]["product_code"] == "TIP-ART-0001"