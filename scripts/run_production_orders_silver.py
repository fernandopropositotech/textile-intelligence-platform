from pathlib import Path

import pandas as pd

from app.services.silver.production_orders_silver import (
    ProductionOrdersSilverService,
)


def main():
    project_root = Path(__file__).resolve().parent.parent

    # 1. Localizar arquivos de origem
    orders_file = (
        project_root
        / "data/lake/bronze/production_orders_synthetic.csv"
    )

    products_file = (
        project_root
        / "data/lake/silver/products_synthetic.csv"
    )

    # 2. Carregar dados
    bronze_df = pd.read_csv(orders_file)
    products_df = pd.read_csv(products_file)

    print(f"Bronze: {len(bronze_df)} ordens")
    print(f"Catálogo Silver: {len(products_df)} produtos")

    # 3. Processar ordens
    service = ProductionOrdersSilverService()

    silver_df = service.process(
        bronze_df,
        products_df,
    )

    # 4. Validar resultado
    assert silver_df["order_code"].is_unique
    assert (silver_df["quantity_planned"] > 0).all()

    assert silver_df["product_code"].isin(
        products_df["product_code"]
    ).all()

    print(f"Silver: {len(silver_df)} ordens")
    print(
        f"Registros removidos: "
        f"{len(bronze_df) - len(silver_df)}"
    )

    # 5. Salvar na Silver
    silver_file = (
        project_root
        / "data/lake/silver/production_orders_synthetic.csv"
    )

    silver_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    silver_df.to_csv(
        silver_file,
        index=False,
        date_format="%Y-%m-%d",
    )

    print("\nDATA QUALITY: PASSED")
    print("Pipeline Bronze → Silver executado com sucesso!")
    print(f"Arquivo: {silver_file}")

    print("\nPrimeiras 5 ordens tratadas:")
    print(silver_df.head().to_string(index=False))


if __name__ == "__main__":
    main()