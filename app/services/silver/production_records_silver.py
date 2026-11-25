
import pandas as pd


class ProductionRecordsSilverService:

    def process(
        self,
        df: pd.DataFrame,
        orders_df: pd.DataFrame,
        machines_df: pd.DataFrame,
        allocations_df: pd.DataFrame,
    ) -> pd.DataFrame:

        silver_df = df.copy()

        required = [
            "order_code",
            "machine_code",
            "production_date",
            "quantity_produced",
        ]

        # 1. Validar colunas obrigatórias
        missing = set(required) - set(silver_df.columns)

        if missing:
            raise ValueError(
                f"DATA QUALITY FAILED: colunas ausentes {missing}"
            )

        # 2. Remover campos nulos
        silver_df = silver_df.dropna(
            subset=required
        ).copy()

        # 3. Padronizar códigos
        for column in ["order_code", "machine_code"]:
            silver_df[column] = (
                silver_df[column]
                .astype(str)
                .str.strip()
                .str.upper()
            )

        silver_df = silver_df[
            (silver_df["order_code"] != "")
            & (silver_df["machine_code"] != "")
        ].copy()

        # 4. Validar quantidades positivas e inteiras
        silver_df["quantity_produced"] = pd.to_numeric(
            silver_df["quantity_produced"],
            errors="coerce",
        )

        silver_df = silver_df[
            (silver_df["quantity_produced"] > 0)
            & (silver_df["quantity_produced"] % 1 == 0)
        ].copy()

        silver_df["quantity_produced"] = (
            silver_df["quantity_produced"].astype("int64")
        )

        # 5. Validar datas
        silver_df["production_date"] = pd.to_datetime(
            silver_df["production_date"],
            errors="coerce",
        ).dt.normalize()

        silver_df = silver_df.dropna(
            subset=["production_date"]
        ).copy()

        # 6. Validar ordens e máquinas existentes
        valid_orders = set(orders_df["order_code"])
        valid_machines = set(machines_df["machine_code"])

        silver_df = silver_df[
            silver_df["order_code"].isin(valid_orders)
            & silver_df["machine_code"].isin(valid_machines)
        ].copy()

        # 7. Validar duplicações
        keys = [
            "order_code",
            "machine_code",
            "production_date",
        ]

        if silver_df.duplicated(subset=keys).any():
            raise ValueError(
                "DATA QUALITY FAILED: registros duplicados."
            )

        # 8. Validar período da ordem
        orders = orders_df[
            ["order_code", "start_date", "due_date"]
        ].copy()

        for column in ["start_date", "due_date"]:
            orders[column] = pd.to_datetime(
                orders[column],
                errors="raise",
            ).dt.normalize()

        if orders[["start_date", "due_date"]].isna().any().any():
            raise ValueError(
                "DATA QUALITY FAILED: datas ausentes nas ordens."
            )

        if (orders["due_date"] < orders["start_date"]).any():
            raise ValueError(
                "DATA QUALITY FAILED: período inválido nas ordens."
            )

        silver_df = silver_df.merge(
            orders,
            on="order_code",
            how="left",
            validate="many_to_one",
        )

        invalid_dates = (
            (silver_df["production_date"] < silver_df["start_date"])
            | (silver_df["production_date"] > silver_df["due_date"])
        )

        if invalid_dates.any():
            raise ValueError(
                "DATA QUALITY FAILED: produção fora do período da ordem."
            )

        # 9. Validar quantidades alocadas
        allocation_keys = ["order_code", "machine_code"]

        if allocations_df.duplicated(
            subset=allocation_keys
        ).any():
            raise ValueError(
                "DATA QUALITY FAILED: alocações duplicadas."
            )

        allocation_totals = allocations_df.set_index(
            allocation_keys
        )["quantity_planned"]

        produced_totals = silver_df.groupby(
            allocation_keys
        )["quantity_produced"].sum()

        unknown = produced_totals.index.difference(
            allocation_totals.index
        )

        if not unknown.empty:
            raise ValueError(
                "DATA QUALITY FAILED: produção sem alocação."
            )

        planned = allocation_totals.reindex(
            produced_totals.index
        )

        if (produced_totals > planned).any():
            raise ValueError(
                "DATA QUALITY FAILED: produção acima da alocação."
            )

        # 10. Validar capacidade diária das máquinas
        hours_per_day = 8

        daily_production = silver_df.groupby(
            ["machine_code", "production_date"]
        )["quantity_produced"].sum().reset_index()

        daily_production = daily_production.merge(
            machines_df[["machine_code", "hourly_capacity"]],
            on="machine_code",
            how="left",
            validate="many_to_one",
        )

        daily_production["daily_capacity"] = (
            daily_production["hourly_capacity"] * hours_per_day
        )

        if daily_production["daily_capacity"].isna().any():
            raise ValueError(
                "DATA QUALITY FAILED: capacidade desconhecida."
            )

        if (
            daily_production["quantity_produced"]
            > daily_production["daily_capacity"]
        ).any():
            raise ValueError(
                "DATA QUALITY FAILED: capacidade diária excedida."
            )

        # 11. Retornar dados tratados
        return silver_df[required].reset_index(drop=True)
