

import pandas as pd


class ProductionGoldService:

    # Método original — preservado
    def create_order_summary(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        gold_df = (
            df.groupby(
                ["order_code", "quantity_planned"],
                as_index=False
            )
            .agg(
                quantity_produced=(
                    "quantity_produced",
                    "sum"
                )
            )
        )

        gold_df["quantity_remaining"] = (
            gold_df["quantity_planned"]
            - gold_df["quantity_produced"]
        )

        gold_df["completion_percentage"] = (
            gold_df["quantity_produced"]
            / gold_df["quantity_planned"]
            * 100
        ).round(2)

        return gold_df

    # Novo método — Industrial Data Platform v0.2
    def create_industrial_order_summary(
        self,
        orders_df: pd.DataFrame,
        records_df: pd.DataFrame,
    ) -> pd.DataFrame:

        # 1. Consolidar produção por ordem
        production_summary = (
            records_df.groupby(
                "order_code",
                as_index=False,
            )
            .agg(
                quantity_produced=(
                    "quantity_produced",
                    "sum",
                )
            )
        )

        # 2. Relacionar planejamento e produção
        gold_df = orders_df.merge(
            production_summary,
            on="order_code",
            how="left",
            validate="one_to_one",
        )

        # 3. Tratar ordens sem produção
        gold_df["quantity_produced"] = (
            gold_df["quantity_produced"]
            .fillna(0)
            .astype("int64")
        )

        # 4. Calcular saldo produtivo
        gold_df["quantity_remaining"] = (
            gold_df["quantity_planned"]
            - gold_df["quantity_produced"]
        )

        # 5. Calcular percentual de conclusão
        gold_df["completion_percentage"] = (
            gold_df["quantity_produced"]
            / gold_df["quantity_planned"]
            * 100
        ).round(2)

        # 6. Classificar situação produtiva
        gold_df["production_status"] = "InProgress"

        gold_df.loc[
            gold_df["quantity_produced"] == 0,
            "production_status"
        ] = "NotStarted"

        gold_df.loc[
            gold_df["quantity_produced"]
            == gold_df["quantity_planned"],
            "production_status"
        ] = "Completed"

        gold_df.loc[
            gold_df["quantity_produced"]
            > gold_df["quantity_planned"],
            "production_status"
        ] = "Overproduced"

        # 7. Organizar colunas
        columns = [
            "order_code",
            "product_code",
            "quantity_planned",
            "quantity_produced",
            "quantity_remaining",
            "completion_percentage",
            "start_date",
            "due_date",
            "status",
            "production_status",
        ]

        return gold_df[columns].reset_index(drop=True)
