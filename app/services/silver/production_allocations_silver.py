import pandas as pd


class ProductionAllocationsSilverService:

    def process(
        self,
        df: pd.DataFrame,
        orders_df: pd.DataFrame,
        machines_df: pd.DataFrame,
    ) -> pd.DataFrame:

        silver_df = df.copy()

        # 1. Remover campos nulos
        silver_df = silver_df.dropna(
            subset=[
                "order_code",
                "machine_code",
                "quantity_planned",
            ]
        ).copy()

        # 2. Padronizar códigos
        for column in ["order_code", "machine_code"]:
            silver_df[column] = (
                silver_df[column]
                .astype(str)
                .str.strip()
                .str.upper()
            )

        # 3. Remover códigos vazios
        silver_df = silver_df[
            (silver_df["order_code"] != "")
            & (silver_df["machine_code"] != "")
        ].copy()

        # 4. Validar quantidades positivas e inteiras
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

        # 5. Validar ordens existentes
        valid_orders = set(
            orders_df["order_code"]
            .dropna()
            .astype(str)
            .str.strip()
            .str.upper()
        )

        silver_df = silver_df[
            silver_df["order_code"].isin(valid_orders)
        ].copy()

        # 6. Validar máquinas existentes
        valid_machines = set(
            machines_df["machine_code"]
            .dropna()
            .astype(str)
            .str.strip()
            .str.upper()
        )

        silver_df = silver_df[
            silver_df["machine_code"].isin(valid_machines)
        ].copy()

        # 7. Remover duplicatas de ordem + máquina
        silver_df = silver_df.drop_duplicates(
            subset=["order_code", "machine_code"]
        )

        # 8. Verificar equilíbrio das alocações
        allocated = silver_df.groupby("order_code")[
            "quantity_planned"
        ].sum()

        planned = orders_df.set_index("order_code")[
            "quantity_planned"
        ]

        if not allocated.sort_index().equals(
            planned.sort_index()
        ):
            raise ValueError(
                "DATA QUALITY FAILED: "
                "quantidades alocadas não correspondem "
                "às quantidades planejadas das ordens."
            )

        return silver_df.reset_index(drop=True)