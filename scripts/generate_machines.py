from faker import Faker
import random
import pandas as pd
from pathlib import Path

# ==========================================
# 1. CONFIGURAÇÃO DO GERADOR
# ==========================================

fake = Faker("pt_BR")
fake.seed_instance(42)
random.seed(42)

# Catálogo de fabricantes e modelos
machine_catalog = {
    "Shima Seiki": [
        "MACH2XS",
        "MACH2S",
        "SWG091N2",
        "SSR112",
    ],
    "Stoll": [
        "CMS 530",
    ],
}

# ==========================================
# 2. GERAÇÃO DOS DADOS SINTÉTICOS
# ==========================================

machines = []

for i in range(1, 51):

    manufacturer = random.choice(list(machine_catalog.keys()))
    model = random.choice(machine_catalog[manufacturer])

    machine = {
        "machine_code": f"TIP-M-{i:03d}",
        "machine_name": model,
        "manufacturer": manufacturer,
        "sector": "Knitting",
        "installation_date": fake.date_between(
            start_date="-10y",
            end_date="today"
        ),
        "status": random.choice(
            ["Running", "Stopped", "Maintenance"]
        ),
        "hourly_capacity": random.randint(20, 80),
    }

    machines.append(machine)

# ==========================================
# 3. VALIDAÇÕES DE QUALIDADE
# ==========================================

# Verificar quantidade de registros
assert len(machines) == 50

# Verificar códigos únicos
assert len({
    machine["machine_code"] for machine in machines
}) == 50

# Verificar fabricante e modelo
assert all(
    machine["machine_name"] in machine_catalog[machine["manufacturer"]]
    for machine in machines
)

# Verificar capacidade produtiva positiva
assert all(
    machine["hourly_capacity"] > 0
    for machine in machines
)

print("Data Quality: PASSED")
print(f"Total de máquinas geradas: {len(machines)}")

# Exibir os primeiros cinco registros
for machine in machines[:5]:
    print(machine)

# ==========================================
# 4. PERSISTÊNCIA NA CAMADA BRONZE
# ==========================================

# Identificar a raiz do projeto TIP
project_root = Path(__file__).resolve().parent.parent

# Definir o diretório Bronze
bronze_path = project_root / "data" / "lake" / "bronze"

# Criar o diretório caso não exista
bronze_path.mkdir(parents=True, exist_ok=True)

# Converter os registros em DataFrame
df = pd.DataFrame(machines)

# Definir o arquivo de saída
output_file = bronze_path / "machines_synthetic.csv"

# Salvar os dados na camada Bronze
df.to_csv(output_file, index=False)

print("\nBRONZE: Dados salvos com sucesso!")
print(f"Arquivo: {output_file}")
print(f"Total de registros: {len(df)}")