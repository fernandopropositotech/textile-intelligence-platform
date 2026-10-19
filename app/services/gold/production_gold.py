import pandas as pd


class ProductionGoldService:

    def create_order_summary(
        self,
        df: pd.DataFrame
    ) -> pd.DataFrame:

        # Agrupa a produção por ordem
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

        # Calcula o saldo restante
        gold_df["quantity_remaining"] = (
            gold_df["quantity_planned"]
            - gold_df["quantity_produced"]
        )

        # Calcula o percentual de conclusão
        gold_df["completion_percentage"] = (
            gold_df["quantity_produced"]
            / gold_df["quantity_planned"]
            * 100
        ).round(2)

        return gold_df