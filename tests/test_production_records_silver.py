
import pandas as pd
import pytest

from app.services.silver.production_records_silver import (
    ProductionRecordsSilverService,
)


@pytest.fixture
def industrial_data():

    orders = pd.DataFrame([
        {
            "order_code": "OP-001",
            "start_date": "2025-01-01",
            "due_date": "2025-01-10",
        }
    ])

    machines = pd.DataFrame([
        {
            "machine_code": "SHM-001",
            "hourly_capacity": 50,
        },
        {
            "machine_code": "SHM-002",
            "hourly_capacity": 50,
        },
    ])

    allocations = pd.DataFrame([
        {
            "order_code": "OP-001",
            "machine_code": "SHM-001",
            "quantity_planned": 1000,
        }
    ])

    records = pd.DataFrame([
        {
            "order_code": "OP-001",
            "machine_code": "SHM-001",
            "production_date": "2025-01-02",
            "quantity_produced": 300,
        },
        {
            "order_code": "OP-001",
            "machine_code": "SHM-001",
            "production_date": "2025-01-03",
            "quantity_produced": 350,
        },
    ])

    return records, orders, machines, allocations


# TESTE 1 — Produção válida
def test_valid_production(industrial_data):

    records, orders, machines, allocations = industrial_data

    service = ProductionRecordsSilverService()

    result = service.process(
        records, orders, machines, allocations
    )

    assert len(result) == 2
    assert result["quantity_produced"].sum() == 650


# TESTE 2 — Quantidade negativa
def test_negative_quantity(industrial_data):

    records, orders, machines, allocations = industrial_data

    records.loc[0, "quantity_produced"] = -100

    service = ProductionRecordsSilverService()

    result = service.process(
        records, orders, machines, allocations
    )

    assert len(result) == 1
    assert result["quantity_produced"].sum() == 350


# TESTE 3 — Registros duplicados
def test_duplicate_records(industrial_data):

    records, orders, machines, allocations = industrial_data

    records = pd.concat(
        [records, records.iloc[[0]]],
        ignore_index=True,
    )

    service = ProductionRecordsSilverService()

    with pytest.raises(ValueError, match="duplicados"):
        service.process(
            records, orders, machines, allocations
        )


# TESTE 4 — Produção acima da alocação
def test_production_above_allocation(industrial_data):

    records, orders, machines, allocations = industrial_data

    allocations.loc[0, "quantity_planned"] = 600

    service = ProductionRecordsSilverService()

    with pytest.raises(ValueError, match="acima da alocação"):
        service.process(
            records, orders, machines, allocations
        )


# TESTE 5 — Produção fora do período
def test_invalid_production_date(industrial_data):

    records, orders, machines, allocations = industrial_data

    records.loc[0, "production_date"] = "2025-01-20"

    service = ProductionRecordsSilverService()

    with pytest.raises(ValueError, match="fora do período"):
        service.process(
            records, orders, machines, allocations
        )


# TESTE 6 — Produção sem alocação
def test_production_without_allocation(industrial_data):

    records, orders, machines, allocations = industrial_data

    records.loc[0, "machine_code"] = "SHM-002"

    service = ProductionRecordsSilverService()

    with pytest.raises(ValueError, match="sem alocação"):
        service.process(
            records, orders, machines, allocations
        )


# TESTE 7 — Capacidade diária excedida
def test_daily_capacity_exceeded(industrial_data):

    records, orders, machines, allocations = industrial_data

    records.loc[0, "quantity_produced"] = 450

    service = ProductionRecordsSilverService()

    with pytest.raises(ValueError, match="capacidade diária excedida"):
        service.process(
            records, orders, machines, allocations
        )
