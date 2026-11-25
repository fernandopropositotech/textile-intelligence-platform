
from pathlib import Path
from collections import defaultdict
from datetime import timedelta
import random

import pandas as pd


BASE = Path("data/lake")
SILVER = BASE / "silver"
BRONZE = BASE / "bronze"

RANDOM_SEED = 42
HOURS_PER_DAY = 8


def generate_production_records():
    rng = random.Random(RANDOM_SEED)

    machines = pd.read_csv(SILVER / "machines_synthetic.csv")
    orders = pd.read_csv(SILVER / "production_orders_synthetic.csv")
    allocations = pd.read_csv(
        SILVER / "production_allocations_synthetic.csv"
    )

    machines["machine_code"] = machines["machine_code"].astype(str)
    orders["order_code"] = orders["order_code"].astype(str)

    orders["start_date"] = pd.to_datetime(orders["start_date"])
    orders["due_date"] = pd.to_datetime(orders["due_date"])

    machine_capacity = dict(
        zip(
            machines["machine_code"],
            machines["hourly_capacity"],
        )
    )

    order_info = orders.set_index("order_code").to_dict("index")

    # Verifica se existem alocações duplicadas.
    allocation_keys = ["order_code", "machine_code"]

    if allocations.duplicated(subset=allocation_keys).any():
        raise ValueError(
            "DATA QUALITY FAILED: alocações duplicadas."
        )

    # Controle da produção acumulada por máquina e dia.
    daily_machine_load = defaultdict(int)

    records = []

    for allocation in allocations.itertuples(index=False):
        order_code = allocation.order_code
        machine_code = allocation.machine_code
        quantity_planned = int(allocation.quantity_planned)

        if order_code not in order_info:
            raise ValueError(
                f"Ordem inexistente: {order_code}"
            )

        if machine_code not in machine_capacity:
            raise ValueError(
                f"Máquina inexistente: {machine_code}"
            )

        if quantity_planned <= 0:
            raise ValueError(
                f"Quantidade alocada inválida: {order_code}"
            )

        order = order_info[order_code]

        start_date = order["start_date"]
        due_date = order["due_date"]

        if pd.isna(start_date) or pd.isna(due_date):
            raise ValueError(
                f"Datas ausentes: {order_code}"
            )

        if due_date < start_date:
            raise ValueError(
                f"Datas inválidas: {order_code}"
            )

        daily_capacity = int(
            machine_capacity[machine_code] * HOURS_PER_DAY
        )

        if daily_capacity <= 0:
            raise ValueError(
                f"Capacidade inválida: {machine_code}"
            )

        # Simula uma meta de produção entre 60% e 100%
        # da quantidade alocada.
        target_quantity = rng.randint(
            max(1, int(quantity_planned * 0.60)),
            quantity_planned,
        )

        remaining = target_quantity
        current_date = start_date

        # Distribui a produção ao longo dos dias.
        while remaining > 0 and current_date <= due_date:
            production_date = current_date.date()

            key = (
                machine_code,
                production_date,
            )

            available_capacity = (
                daily_capacity - daily_machine_load[key]
            )

            if available_capacity > 0:
                produced = min(
                    remaining,
                    available_capacity,
                )

                records.append({
                    "order_code": order_code,
                    "machine_code": machine_code,
                    "production_date": production_date.isoformat(),
                    "quantity_produced": produced,
                })

                daily_machine_load[key] += produced
                remaining -= produced

            current_date += timedelta(days=1)

    df = pd.DataFrame(
        records,
        columns=[
            "order_code",
            "machine_code",
            "production_date",
            "quantity_produced",
        ],
    )

    # ==========================================
    # DATA QUALITY
    # ==========================================

    if df.empty:
        raise ValueError(
            "DATA QUALITY FAILED: nenhum registro gerado."
        )

    # Registros devem ter quantidade positiva.
    if (df["quantity_produced"] <= 0).any():
        raise ValueError(
            "DATA QUALITY FAILED: produção inválida."
        )

    # Não pode haver duplicação de ordem, máquina e data.
    if df.duplicated(
        subset=[
            "order_code",
            "machine_code",
            "production_date",
        ]
    ).any():
        raise ValueError(
            "DATA QUALITY FAILED: registros duplicados."
        )

    # Quantidade planejada por ordem e máquina.
    allocation_totals = allocations.set_index(
        ["order_code", "machine_code"]
    )["quantity_planned"]

    # Quantidade produzida por ordem e máquina.
    produced_totals = df.groupby(
        ["order_code", "machine_code"]
    )["quantity_produced"].sum()

    # Verifica se existem registros de produção
    # sem uma alocação correspondente.
    unknown_allocations = produced_totals.index.difference(
        allocation_totals.index
    )

    if not unknown_allocations.empty:
        raise ValueError(
            "DATA QUALITY FAILED: produção sem alocação."
        )

    # CORREÇÃO:
    # Alinha os índices antes de comparar as quantidades.
    planned_for_produced = allocation_totals.reindex(
        produced_totals.index
    )

    if planned_for_produced.isna().any():
        raise ValueError(
            "DATA QUALITY FAILED: alocação não encontrada."
        )

    # A produção não pode ultrapassar a alocação.
    if (produced_totals > planned_for_produced).any():
        raise ValueError(
            "DATA QUALITY FAILED: produção acima da alocação."
        )

    # Verifica a capacidade diária de cada máquina.
    for (machine_code, production_date), total in daily_machine_load.items():
        maximum_capacity = (
            machine_capacity[machine_code] * HOURS_PER_DAY
        )

        if total > maximum_capacity:
            raise ValueError(
                "DATA QUALITY FAILED: capacidade diária excedida "
                f"na máquina {machine_code} em {production_date}."
            )

    # ==========================================
    # SALVAR BRONZE
    # ==========================================

    BRONZE.mkdir(
        parents=True,
        exist_ok=True,
    )

    output = BRONZE / "production_records_synthetic.csv"

    df.to_csv(
        output,
        index=False,
    )

    print("DATA QUALITY: PASSED")
    print(f"Registros de produção: {len(df)}")
    print(
        f"Quantidade produzida: "
        f"{df['quantity_produced'].sum()}"
    )
    print(f"Arquivo: {output}")


if __name__ == "__main__":
    generate_production_records()
