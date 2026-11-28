
import pandas as pd
import pytest

from app.services.gold.production_gold import ProductionGoldService


@pytest.fixture
def orders_df():

    return pd.DataFrame({
        "order_code": ["OP-001", "OP-002", "OP-003", "OP-004"],
        "product_code": ["ART-001"] * 4,
        "quantity_planned": [1000, 800, 500, 400],
        "start_date": ["2025-01-01"] * 4,
        "due_date": ["2025-01-15"] * 4,
        "status": ["Planned"] * 4,
    })


@pytest.fixture
def records_df():

    return pd.DataFrame({
        "order_code": [
            "OP-001",
            "OP-001",
            "OP-002",
            "OP-004",
        ],
        "quantity_produced": [
            300,
            400,
            800,
            450,
        ],
    })


@pytest.fixture
def gold_df(orders_df, records_df):

    service = ProductionGoldService()

    return service.create_industrial_order_summary(
        orders_df,
        records_df,
    ).set_index("order_code")


# Teste 1 — Preservar todas as ordens
def test_preserve_all_orders(gold_df):

    assert len(gold_df) == 4


# Teste 2 — Consolidar produção
def test_production_aggregation(gold_df):

    assert gold_df.loc[
        "OP-001", "quantity_produced"
    ] == 700


# Teste 3 — Calcular saldo produtivo
def test_quantity_remaining(gold_df):

    assert gold_df.loc[
        "OP-001", "quantity_remaining"
    ] == 300


# Teste 4 — Calcular percentual de conclusão
def test_completion_percentage(gold_df):

    assert gold_df.loc[
        "OP-001", "completion_percentage"
    ] == 70.0


# Teste 5 — Ordem em produção
def test_in_progress_status(gold_df):

    assert gold_df.loc[
        "OP-001", "production_status"
    ] == "InProgress"


# Teste 6 — Ordem concluída
def test_completed_status(gold_df):

    assert gold_df.loc[
        "OP-002", "production_status"
    ] == "Completed"


# Teste 7 — Ordem sem produção
def test_not_started_status(gold_df):

    assert gold_df.loc[
        "OP-003", "quantity_produced"
    ] == 0

    assert gold_df.loc[
        "OP-003", "production_status"
    ] == "NotStarted"


# Teste 8 — Produção acima do planejado
def test_overproduced_status(gold_df):

    assert gold_df.loc[
        "OP-004", "production_status"
    ] == "Overproduced"

    assert gold_df.loc[
        "OP-004", "completion_percentage"
    ] == 112.5


# Teste 9 — Reconciliação dos dados
def test_data_reconciliation(
    gold_df,
    orders_df,
    records_df,
):

    assert (
        gold_df["quantity_planned"].sum()
        == orders_df["quantity_planned"].sum()
    )

    assert (
        gold_df["quantity_produced"].sum()
        == records_df["quantity_produced"].sum()
    )


# Teste 10 — Preservar status original
def test_original_status_preserved(gold_df):

    assert (gold_df["status"] == "Planned").all()
