from pathlib import Path

import pandas as pd

from app.services.silver.production_allocations_silver import (
    ProductionAllocationsSilverService,
)


def main():
    project_root = Path(__file__).resolve().parent.parent

    # 1. Localizar arquivos
    bronze_file = (
        project_root
        / "data/lake/bronze/production_allocations_synthetic.csv"
    )

    orders_file = (
        project_root
        / "data/lake/silver/production_orders_synthetic.csv"
    )

    machines_file = (
        project_root
        / "data/lake/silver/machines_synthetic.csv"
    )

    # 2. Carregar dados
    bronze_df = pd.read_csv(bronze_file)
    orders_df = pd.read_csv(orders_file)
    machines_df = pd.read_csv(machines_file)

    print(f"Bronze: {len(bronze_df)} alocações")
    print(f"Ordens disponíveis: {len(orders_df)}")
    print(f"Máquinas disponíveis: {len(machines_df)}")

    # 3. Processar Silver
    service = ProductionAllocationsSilverService()

    silver_df = service.process(
        bronze_df,
        orders_df,
        machines_df,
    )

    # 4. Verificar resultado
    print(f"\nSilver: {len(silver_df)} alocações")
    print(
        f"Registros removidos: "
        f"{len(bronze_df) - len(silver_df)}"
    )

    # 5. Salvar somente após validação
    silver_file = (
        project_root
        / "data/lake/silver/production_allocations_synthetic.csv"
    )

    silver_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    silver_df.to_csv(silver_file, index=False)

    print("\nDATA QUALITY: PASSED")
    print("Pipeline Bronze → Silver executado com sucesso!")
    print(f"Arquivo: {silver_file}")

    print("\nPrimeiras 10 alocações:")
    print(silver_df.head(10).to_string(index=False))


if __name__ == "__main__":
    main()