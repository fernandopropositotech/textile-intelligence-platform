
import pandas as pd
from sqlalchemy import text

from app.database.session import SessionLocal
from app.services.gold.production_gold import ProductionGoldService
from app.services.lake_storage import LakeStorageService


class ProductionPipeline:

    def extract(self) -> pd.DataFrame:

        query = text("""
            SELECT
                po.order_code,
                po.quantity_planned,
                COALESCE(
                    pr.quantity_produced, 0
                ) AS quantity_produced
            FROM production_orders AS po
            LEFT JOIN production_records AS pr
                ON pr.production_order_id = po.id
            ORDER BY po.order_code
        """)

        with SessionLocal() as session:
            result = session.execute(query)

            df = pd.DataFrame(
                result.fetchall(),
                columns=result.keys()
            )

        return df

    def run(self) -> pd.DataFrame:

        # 1. Extrair dados do PostgreSQL
        df = self.extract()

        # 2. Transformar em indicadores Gold
        gold_service = ProductionGoldService()
        gold_df = gold_service.create_order_summary(df)

        # 3. Salvar indicadores na camada Gold
        storage = LakeStorageService()

        gold_path = storage.save_gold(
            gold_df,
            "production_order_summary.csv"
        )

        print(f"Gold salva em: {gold_path}")

        return gold_df
