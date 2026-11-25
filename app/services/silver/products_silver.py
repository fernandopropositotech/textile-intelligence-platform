import pandas as pd


class ProductsSilverService:

    def process(self, df: pd.DataFrame) -> pd.DataFrame:

        silver_df = df.copy()

        # 1. Remover registros nulos
        silver_df = silver_df.dropna(
            subset=["product_code", "description"]
        )

        # 2. Padronizar códigos
        silver_df["product_code"] = (
            silver_df["product_code"]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        # 3. Padronizar descrições
        silver_df["description"] = (
            silver_df["description"]
            .astype(str)
            .str.strip()
        )

        # 4. Remover campos vazios
        silver_df = silver_df[
            (silver_df["product_code"] != "") &
            (silver_df["description"] != "")
        ].copy()

        # 5. Remover códigos duplicados
        silver_df = silver_df.drop_duplicates(
            subset=["product_code"]
        )

        return silver_df.reset_index(drop=True)