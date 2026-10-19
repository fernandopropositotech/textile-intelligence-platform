from sqlalchemy import text

from app.database.session import SessionLocal


def get_production_summary(order_code: str) -> dict | None:
    """
    Calcula os indicadores de produção de uma ordem.
    """

    query = text("""
        SELECT
            po.order_code,
            po.quantity_planned AS planejado,

            COALESCE(
                SUM(pr.quantity_produced), 0
            ) AS produzido,

            po.quantity_planned -
            COALESCE(
                SUM(pr.quantity_produced), 0
            ) AS restante,

            ROUND(
                100.0 * COALESCE(
                    SUM(pr.quantity_produced), 0
                ) / po.quantity_planned,
                2
            ) AS percentual_conclusao

        FROM production_orders AS po

        LEFT JOIN production_records AS pr
            ON pr.production_order_id = po.id

        WHERE po.order_code = :order_code

        GROUP BY
            po.id,
            po.order_code,
            po.quantity_planned
    """)

    with SessionLocal() as session:
        result = session.execute(
            query,
            {"order_code": order_code},
        ).mappings().first()

        if result is None:
            return None

        return dict(result)