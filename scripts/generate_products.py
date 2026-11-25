import random
from pathlib import Path

import pandas as pd

# Garantir resultados reproduzíveis
random.seed(42)

# Catálogo de artigos de malharia
product_types = [
    "Blusa feminina",
    "Suéter masculino",
    "Cardigã feminino",
    "Vestido de malha",
    "Colete de tricô",
    "Calça de malha",
    "Saia de tricô",
    "Jaqueta de malha",
]

materials = [
    "Algodão",
    "Lã",
    "Viscose",
    "Acrílico",
    "Poliéster",
    "Linho",
]

# Gerar 500 produtos
products = []

for i in range(1, 501):
    product_type = random.choice(product_types)
    material = random.choice(materials)

    products.append({
        "product_code": f"TIP-ART-{i:04d}",
        "description": f"{product_type} em {material}",
    })

# Validação dos dados
assert len(products) == 500
assert len({p["product_code"] for p in products}) == 500
assert all(p["description"] for p in products)

print("DATA QUALITY: PASSED")
print(f"Total de produtos gerados: {len(products)}")

# Salvar na camada Bronze
project_root = Path(__file__).resolve().parent.parent

bronze_dir = project_root / "data" / "lake" / "bronze"
bronze_dir.mkdir(parents=True, exist_ok=True)

output_file = bronze_dir / "products_synthetic.csv"

df = pd.DataFrame(products)
df.to_csv(output_file, index=False)

print("\nBRONZE: Produtos salvos com sucesso!")
print(f"Arquivo: {output_file}")

print("\nPrimeiros 5 produtos:")
print(df.head().to_string(index=False))