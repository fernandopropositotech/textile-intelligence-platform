import pandas as pd

from app.services.production_pipeline import ProductionPipeline


def test_production_pipeline(tmp_path, monkeypatch):

    # Dados simulados para não depender do PostgreSQL
    dados = pd.DataFrame([
        {
            "order_code": "OP-2026-001",
            "quantity_planned": 1000,
            "quantity_produced": 120,
        },
        {
            "order_code": "OP-2026-001",
            "quantity_planned": 1000,
            "quantity_produced": 180,
        },
    ])

    monkeypatch.setattr(
        ProductionPipeline,
        "extract",
        lambda self: dados,
    )

    # Redireciona a gravação para uma pasta temporária
    from app.services.lake_storage import LakeStorageService

    def save_gold_test(self, df, filename):
        path = tmp_path / filename
        df.to_csv(path, index=False)
        return str(path)

    monkeypatch.setattr(
        LakeStorageService,
        "save_gold",
        save_gold_test,
    )

    resultado = ProductionPipeline().run()

    arquivo = tmp_path / "production_order_summary.csv"

    assert arquivo.exists()
    assert resultado.iloc[0]["quantity_produced"] == 300
    assert resultado.iloc[0]["quantity_remaining"] == 700
    assert resultado.iloc[0]["completion_percentage"] == 30.0

    salvo = pd.read_csv(arquivo)
    assert salvo.iloc[0]["quantity_produced"] == 300