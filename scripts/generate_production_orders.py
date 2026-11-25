import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd


# Resultados reproduzíveis
random.seed(42)

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PRODUCTS_FILE = (
    PROJECT_ROOT / "data/lake/silver/products_synthetic.csv"
)

OUTPUT_FILE = (
    PROJECT_ROOT / "data/lake/bronze/production_orders_synthetic.csv"
)

# 1. Carregar os produtos existentes
products_df = pd.read_csv(PRODUCTS_FILE)

product_codes = products_df["product_code"].dropna().tolist()

assert len(product_codes) > 0
assert len(product_codes) == len(set(product_codes))

# 2. Configurar a simulação
TOTAL_ORDERS = 1000

START_DATE = date(2025, 1, 1)
END_DATE = date(2025, 12, 31)

statuses = ["Planned", "InProgress", "Completed"]

orders = []

# 3. Gerar ordens de produção
for i in range(1, TOTAL_ORDERS + 1):

    product_code = random.choice(product_codes)

    quantity_planned = random.randint(100, 5000)

    days_range = (END_DATE - START_DATE).days

    start_date = START_DATE + timedelta(
        days=random.randint(0, days_range)
    )

    production_days = random.randint(3, 30)

    due_date = start_date + timedelta(
        days=production_days
    )

    status = random.choice(statuses)

    orders.append({
        "order_code": f"TIP-OP-{i:05d}",
        "product_code": product_code,
        "quantity_planned": quantity_planned,
        "start_date": start_date,
        "due_date": due_date,
        "status": status,
    })

# 4. Criar DataFrame
df = pd.DataFrame(orders)

# 5. Validar qualidade dos dados
assert len(df) == TOTAL_ORDERS

assert df["order_code"].is_unique

assert (df["quantity_planned"] > 0).all()

assert (df["due_date"] >= df["start_date"]).all()

assert df["product_code"].isin(product_codes).all()

assert df.notna().all().all()

print("DATA QUALITY: PASSED")
print(f"Ordens geradas: {len(df)}")
print(f"Produtos utilizados: {df['product_code'].nunique()}")

# 6. Salvar na Bronze
OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

df.to_csv(OUTPUT_FILE, index=False)

print("\nBRONZE: Ordens de produção salvas!")
print(f"Arquivo: {OUTPUT_FILE}")

print("\nPrimeiras 5 ordens:")
print(df.head().to_string(index=False))