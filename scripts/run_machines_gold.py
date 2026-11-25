import pandas as pd
from pathlib import Path

from app.services.gold.machine_gold import MachineGoldService


def main():
    project_root = Path(__file__).resolve().parent.parent

    silver_file = (
        project_root / "data" / "lake" / "silver" / "machines_synthetic.csv"
    )

    gold_dir = project_root / "data" / "lake" / "gold"
    gold_dir.mkdir(parents=True, exist_ok=True)

    gold_file = gold_dir / "machines_sector_summary.csv"

    # 1. Ler dados tratados da Silver
    silver_df = pd.read_csv(silver_file)

    print(f"Silver: {len(silver_df)} máquinas")

    # 2. Gerar indicadores Gold
    service = MachineGoldService()
    gold_df = service.create_sector_summary(silver_df)

    # 3. Salvar resultado
    gold_df.to_csv(gold_file, index=False)

    print("\nGOLD — Resumo por setor:")
    print(gold_df.to_string(index=False))
    print(f"\nArquivo salvo: {gold_file}")


if __name__ == "__main__":
    main()