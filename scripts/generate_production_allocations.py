import random
from pathlib import Path

import pandas as pd


random.seed(42)

PROJECT_ROOT = Path(__file__).resolve().parent.parent

ORDERS_FILE = (
    PROJECT_ROOT / "data/lake/silver/production_orders_synthetic.csv"
)

MACHINES_FILE = (
    PROJECT_ROOT / "data/lake/silver/machines_synthetic.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data/lake/bronze/production_allocations_synthetic.csv"
)


def split_quantity(total, parts):
    """Distribui uma quantidade inteira em parcelas positivas."""

    cuts = sorted(random.sample(range(1, total), parts - 1))

    boundaries = [0] + cuts + [total]

    return [
        boundaries[i + 1] - boundaries[i]
        for i in range(parts)
    ]


def main():

    # 1. Carregar ordens e máquinas da Silver
    orders_df = pd.read_csv(ORDERS_FILE)
    machines_df = pd.read_csv(MACHINES_FILE)

    assert orders_df["order_code"].is_unique
    assert machines_df["machine_code"].is_unique

    machine_codes = machines_df["machine_code"].tolist()

    assert len(machine_codes) > 0

    allocations = []

    # 2. Distribuir cada ordem entre máquinas
    for order in orders_df.itertuples(index=False):

        quantity = int(order.quantity_planned)

        # Cada ordem utiliza de 1 a 3 máquinas
        max_machines = min(3, len(machine_codes), quantity)

        number_of_machines = random.randint(
            1,
            max_machines,
        )

        selected_machines = random.sample(
            machine_codes,
            number_of_machines,
        )

        quantities = split_quantity(
            quantity,
            number_of_machines,
        )

        for machine_code, allocated_quantity in zip(
            selected_machines,
            quantities,
        ):

            allocations.append({
                "order_code": order.order_code,
                "machine_code": machine_code,
                "quantity_planned": allocated_quantity,
            })

    # 3. Criar DataFrame
    df = pd.DataFrame(allocations)

    # 4. Validar qualidade dos dados
    assert not df.empty

    assert (df["quantity_planned"] > 0).all()

    assert not df.duplicated(
        subset=["order_code", "machine_code"]
    ).any()

    assert df["order_code"].isin(
        orders_df["order_code"]
    ).all()

    assert df["machine_code"].isin(
        machines_df["machine_code"]
    ).all()

    # 5. Verificar se cada ordem foi totalmente distribuída
    allocated_totals = df.groupby("order_code")[
        "quantity_planned"
    ].sum()

    planned_totals = orders_df.set_index("order_code")[
        "quantity_planned"
    ]

    assert allocated_totals.sort_index().equals(
        planned_totals.sort_index()
    )

    print("DATA QUALITY: PASSED")
    print(f"Ordens distribuídas: {len(orders_df)}")
    print(f"Máquinas disponíveis: {len(machine_codes)}")
    print(f"Registros de alocação: {len(df)}")

    # 6. Salvar na Bronze
    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(OUTPUT_FILE, index=False)

    print("\nBRONZE: Alocações salvas com sucesso!")
    print(f"Arquivo: {OUTPUT_FILE}")

    print("\nPrimeiras 10 alocações:")
    print(df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()