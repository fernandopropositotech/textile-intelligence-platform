
from pathlib import Path

import pandas as pd

from app.services.gold.production_gold import ProductionGoldService


def main():

    silver_path = Path("data/lake/silver")
    gold_path = Path("data/lake/gold")

    gold_path.mkdir(parents=True, exist_ok=True)

    # 1. Leitura dos dados Silver
    orders_df = pd.read_csv(
        silver_path / "production_orders_synthetic.csv"
    )

    records_df = pd.read_csv(
        silver_path / "production_records_synthetic.csv"
    )

    print(f"Ordens Silver: {len(orders_df)}")
    print(f"Registros de produção Silver: {len(records_df)}")

    # 2. Processamento Gold
    service = ProductionGoldService()

    gold_df = service.create_industrial_order_summary(
        orders_df,
        records_df,
    )

    # 3. Validação da quantidade de ordens
    if len(gold_df) != len(orders_df):
        raise ValueError("Quantidade de ordens divergente")

    # 4. Validação da quantidade planejada
    if (
        gold_df["quantity_planned"].sum()
        != orders_df["quantity_planned"].sum()
    ):
        raise ValueError("Quantidade planejada divergente")

    # 5. Validação da quantidade produzida
    if (
        gold_df["quantity_produced"].sum()
        != records_df["quantity_produced"].sum()
    ):
        raise ValueError("Quantidade produzida divergente")

    # 6. Persistência dos dados Gold
    output_path = (
        gold_path / "production_order_summary_synthetic.csv"
    )

    gold_df.to_csv(output_path, index=False)

    # 7. Indicadores consolidados
    print("\nDATA QUALITY: PASSED")
    print(f"Ordens Gold: {len(gold_df)}")
    print(f"Total planejado: {gold_df['quantity_planned'].sum()}")
    print(f"Total produzido: {gold_df['quantity_produced'].sum()}")
    print(f"Saldo produtivo: {gold_df['quantity_remaining'].sum()}")

    print(f"Arquivo: {output_path}")


if __name__ == "__main__":
    main()
