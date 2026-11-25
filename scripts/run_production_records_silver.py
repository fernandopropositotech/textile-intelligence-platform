
from pathlib import Path

import pandas as pd

from app.services.silver.production_records_silver import (
    ProductionRecordsSilverService,
)


BASE = Path("data/lake")
BRONZE = BASE / "bronze"
SILVER = BASE / "silver"


def main():

    # 1. EXTRAÇÃO — Leitura dos dados
    records_df = pd.read_csv(
        BRONZE / "production_records_synthetic.csv"
    )

    orders_df = pd.read_csv(
        SILVER / "production_orders_synthetic.csv"
    )

    machines_df = pd.read_csv(
        SILVER / "machines_synthetic.csv"
    )

    allocations_df = pd.read_csv(
        SILVER / "production_allocations_synthetic.csv"
    )

    print(f"Registros Bronze: {len(records_df)}")

    # 2. TRANSFORMAÇÃO — Tratamento e validação
    service = ProductionRecordsSilverService()

    silver_df = service.process(
        df=records_df,
        orders_df=orders_df,
        machines_df=machines_df,
        allocations_df=allocations_df,
    )

    # Impede a publicação de uma Silver vazia
    if silver_df.empty:
        raise ValueError(
            "DATA QUALITY FAILED: nenhum registro válido."
        )

    # 3. CARGA — Gravação dos dados tratados
    SILVER.mkdir(parents=True, exist_ok=True)

    output = SILVER / "production_records_synthetic.csv"

    silver_df.to_csv(
        output,
        index=False,
        date_format="%Y-%m-%d",
    )

    # 4. Indicadores do pipeline
    print("DATA QUALITY: PASSED")
    print(f"Registros Silver: {len(silver_df)}")
    print(f"Registros descartados: {len(records_df) - len(silver_df)}")
    print(f"Quantidade produzida: {silver_df['quantity_produced'].sum()}")
    print(f"Arquivo: {output}")


if __name__ == "__main__":
    main()
