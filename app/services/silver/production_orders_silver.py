import pandas as pd


class ProductionOrdersSilverService:

    VALID_STATUSES = {"Planned", "InProgress", "Completed"}

    def process(
        self,
        df: pd.DataFrame,
        products_df: pd.DataFrame,
    ) -> pd.DataFrame:

        silver_df = df.copy()

        # 1. Remover registros incompletos
        required_columns = [
            "order_code",
            "product_code",
            "quantity_planned",
            "start_date",
            "due_date",
            "status",
        ]

        silver_df = silver_df.dropna(
            subset=required_columns
        ).copy()

        # 2. Padronizar códigos
        for column in ["order_code", "product_code"]:
            silver_df[column] = (
                silver_df[column]
                .astype(str)
                .str.strip()
                .str.upper()
            )

        silver_df["status"] = (
            silver_df["status"].astype(str).str.strip()
        )

        # 3. Validar quantidades
        silver_df["quantity_planned"] = pd.to_numeric(
            silver_df["quantity_planned"],
            errors="coerce",
        )

        silver_df = silver_df[
            (silver_df["quantity_planned"] > 0)
            & (silver_df["quantity_planned"] % 1 == 0)
        ].copy()

        silver_df["quantity_planned"] = (
            silver_df["quantity_planned"].astype(int)
        )

        # 4. Validar datas
        for column in ["start_date", "due_date"]:
            silver_df[column] = pd.to_datetime(
                silver_df[column],
                errors="coerce",
            )

        silver_df = silver_df[
            silver_df["start_date"].notna()
            & silver_df["due_date"].notna()
            & (silver_df["due_date"] >= silver_df["start_date"])
        ].copy()

        # 5. Validar status
        silver_df = silver_df[
            silver_df["status"].isin(self.VALID_STATUSES)
        ].copy()

        # 6. Verificar produtos existentes
        valid_products = set(
            products_df["product_code"]
            .dropna()
            .astype(str)
            .str.strip()
            .str.upper()
        )

        silver_df = silver_df[
            silver_df["product_code"].isin(valid_products)
        ].copy()

        # 7. Remover códigos vazios e duplicados
        silver_df = silver_df[
            (silver_df["order_code"] != "")
            & (silver_df["product_code"] != "")
        ].copy()

        silver_df = silver_df.drop_duplicates(
            subset=["order_code"]
        )

        return silver_df.reset_index(drop=True)