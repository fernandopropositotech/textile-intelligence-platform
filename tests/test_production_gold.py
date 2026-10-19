import pandas as pd

from app.services.gold.production_gold import ProductionGoldService


def test_create_order_summary():

    dados = pd.DataFrame([
        {
            "order_code": "OP-2026-001",
            "quantity_planned": 1000,
            "quantity_produced": 120,
        },
        {
            "order_code": "OP-2026-001",
            "quantity_planned": 1000,
            "quantity_produced": 100,
        },
        {
            "order_code": "OP-2026-001",
            "quantity_planned": 1000,
            "quantity_produced": 80,
        },
    ])

    service = ProductionGoldService()
    resultado = service.create_order_summary(dados)

    assert len(resultado) == 1
    assert resultado.iloc[0]["quantity_planned"] == 1000
    assert resultado.iloc[0]["quantity_produced"] == 300
    assert resultado.iloc[0]["quantity_remaining"] == 700
    assert resultado.iloc[0]["completion_percentage"] == 30.0