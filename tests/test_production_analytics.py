from decimal import Decimal

from app.services.production_analytics import get_production_summary


def test_production_summary():
    result = get_production_summary("OP-2026-001")

    assert result is not None
    assert result["planejado"] == 1000
    assert result["produzido"] == 300
    assert result["restante"] == 700
    assert result["percentual_conclusao"] == Decimal("30.00")