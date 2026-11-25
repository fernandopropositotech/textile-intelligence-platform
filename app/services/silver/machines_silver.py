import pandas as pd


class MachinesSilverService:

    def process(self, df: pd.DataFrame) -> pd.DataFrame:

        silver_df = df.copy()

        # 1. Remover registros com campos obrigatórios nulos
        silver_df = silver_df.dropna(
            subset=[
                "machine_code",
                "machine_name",
                "manufacturer",
                "hourly_capacity",
            ]
        )

        # 2. Padronizar os códigos das máquinas
        silver_df["machine_code"] = (
            silver_df["machine_code"]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        # 3. Remover códigos vazios
        silver_df = silver_df[
            silver_df["machine_code"] != ""
        ].copy()

        # 4. Converter capacidade para número
        silver_df["hourly_capacity"] = pd.to_numeric(
            silver_df["hourly_capacity"],
            errors="coerce"
        )

        # 5. Remover capacidades inválidas
        silver_df = silver_df[
            silver_df["hourly_capacity"] > 0
        ].copy()

        # 6. Remover duplicatas após padronização
        silver_df = silver_df.drop_duplicates(
            subset=["machine_code"]
        )

        return silver_df.reset_index(drop=True)