import pandas as pd
from pathlib import Path

from app.services.silver.machines_silver import MachinesSilverService


def main():
    project_root = Path(__file__).resolve().parent.parent

    bronze_file = (
        project_root / "data" / "lake" / "bronze" / "machines_synthetic.csv"
    )

    silver_dir = project_root / "data" / "lake" / "silver"
    silver_dir.mkdir(parents=True, exist_ok=True)

    silver_file = silver_dir / "machines_synthetic.csv"

    # 1. Extração: ler dados da Bronze
    bronze_df = pd.read_csv(bronze_file)

    print(f"Bronze: {len(bronze_df)} registros")

    # 2. Transformação: aplicar regras de qualidade
    service = MachinesSilverService()
    silver_df = service.process(bronze_df)

    print(f"Silver: {len(silver_df)} registros")
    print(f"Registros removidos: {len(bronze_df) - len(silver_df)}")

    # 3. Persistência: salvar dados tratados
    silver_df.to_csv(silver_file, index=False)

    print("Pipeline Bronze → Silver executado com sucesso!")
    print(f"Arquivo: {silver_file}")


if __name__ == "__main__":
    main()