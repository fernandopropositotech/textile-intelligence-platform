import pandas as pd
from pathlib import Path

from app.services.silver.products_silver import ProductsSilverService


def main():
    project_root = Path(__file__).resolve().parent.parent

    # 1. Localizar arquivo Bronze
    bronze_file = (
        project_root / "data" / "lake" / "bronze" / "products_synthetic.csv"
    )

    # 2. Preparar diretório Silver
    silver_dir = project_root / "data" / "lake" / "silver"
    silver_dir.mkdir(parents=True, exist_ok=True)

    silver_file = silver_dir / "products_synthetic.csv"

    # 3. Extrair dados Bronze
    bronze_df = pd.read_csv(bronze_file)

    print(f"Bronze: {len(bronze_df)} produtos")

    # 4. Transformar dados
    service = ProductsSilverService()
    silver_df = service.process(bronze_df)

    print(f"Silver: {len(silver_df)} produtos")
    print(f"Registros removidos: {len(bronze_df) - len(silver_df)}")

    # 5. Salvar dados tratados
    silver_df.to_csv(silver_file, index=False)

    print("\nPipeline Bronze → Silver executado com sucesso!")
    print(f"Arquivo: {silver_file}")


if __name__ == "__main__":
    main()