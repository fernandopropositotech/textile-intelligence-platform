import pandas as pd

from app.services.silver.products_silver import ProductsSilverService


def test_products_silver_removes_invalid_records():

    bronze_df = pd.DataFrame([
        {
            "product_code": "TIP-ART-001",
            "description": "Blusa feminina em algodão",
        },
        {
            "product_code": "TIP-ART-001",
            "description": "Blusa feminina em algodão",
        },
        {
            "product_code": "TIP-ART-002",
            "description": None,
        },
        {
            "product_code": "TIP-ART-003",
            "description": "Suéter masculino em lã",
        },
    ])

    service = ProductsSilverService()
    silver_df = service.process(bronze_df)

    assert len(silver_df) == 2

    assert silver_df["product_code"].is_unique

    assert silver_df["description"].notna().all()

    assert set(silver_df["product_code"]) == {
        "TIP-ART-001",
        "TIP-ART-003",
    }


def test_products_silver_normalizes_codes():

    bronze_df = pd.DataFrame([
        {
            "product_code": "TIP-ART-001",
            "description": "Blusa feminina",
        },
        {
            "product_code": " tip-art-001 ",
            "description": "Blusa feminina",
        },
    ])

    service = ProductsSilverService()
    silver_df = service.process(bronze_df)

    assert len(silver_df) == 1

    assert silver_df.iloc[0]["product_code"] == "TIP-ART-001"