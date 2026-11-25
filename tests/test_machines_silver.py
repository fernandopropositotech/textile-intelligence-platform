import pandas as pd

from app.services.silver.machines_silver import MachinesSilverService


def test_machines_silver_removes_invalid_records():

    bronze_df = pd.DataFrame([
        {
            "machine_code": "TIP-M-001",
            "machine_name": "MACH2XS",
            "manufacturer": "Shima Seiki",
            "hourly_capacity": 50,
        },
        {
            "machine_code": "TIP-M-001",
            "machine_name": "MACH2XS",
            "manufacturer": "Shima Seiki",
            "hourly_capacity": 50,
        },
        {
            "machine_code": "TIP-M-002",
            "machine_name": "SSR112",
            "manufacturer": "Shima Seiki",
            "hourly_capacity": -10,
        },
        {
            "machine_code": "TIP-M-003",
            "machine_name": "MACH2S",
            "manufacturer": "Shima Seiki",
            "hourly_capacity": 40,
        },
    ])

    service = MachinesSilverService()

    silver_df = service.process(bronze_df)

    assert len(silver_df) == 2

    assert silver_df["machine_code"].is_unique

    assert (silver_df["hourly_capacity"] > 0).all()

    assert set(silver_df["machine_code"]) == {
        "TIP-M-001",
        "TIP-M-003",
    }
def test_machines_silver_normalizes_codes_before_deduplication():
    bronze_df = pd.DataFrame([
        {
            "machine_code": "TIP-M-001",
            "machine_name": "MACH2XS",
            "manufacturer": "Shima Seiki",
            "hourly_capacity": 50,
        },
        {
            "machine_code": " tip-m-001 ",
            "machine_name": "MACH2XS",
            "manufacturer": "Shima Seiki",
            "hourly_capacity": 50,
        },
    ])

    service = MachinesSilverService()
    silver_df = service.process(bronze_df)

    assert len(silver_df) == 1
    assert silver_df.iloc[0]["machine_code"] == "TIP-M-001"