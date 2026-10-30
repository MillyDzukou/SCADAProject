from datetime import datetime
from zoneinfo import ZoneInfo

# =====================================================
# 1. Simulation configuration
# =====================================================

SIMULATION_CONFIG = {
    "start_time": datetime(
        2026,10,1,0,0, tzinfo=ZoneInfo("UTC")
        ),
    "duration_days": 7, 
    "sampling_interval_minutes": 15,
    "random_seed": 42,
}

# =====================================================
# 2. Equipment configuration
# =====================================================

WELLS = [
    {
        "equipment_id": "WELL-001",
        "equipment_type": "well",
        "initial_tubing_pressure_kpa": 5200,
        "initial_casing_pressure_kpa": 4800,
        "initial_temperature_c": 65,
        "initial_choke_position_pct": 60,
        "downstream_pressure_kpa": 2500,  # Illustrative simulation parameters
        "reference_gas_rate_m3_h": 5000,
        "reference_oil_rate_m3_h": 2.0,
        "reference_water_rate_m3_h": 0.8,
    },
    {
        "equipment_id": "WELL-002",
        "equipment_type": "well",
        "initial_tubing_pressure_kpa": 4900,
        "initial_casing_pressure_kpa": 4500,
        "initial_temperature_c": 62,
        "initial_choke_position_pct": 55,
        "downstream_pressure_kpa": 2200,
        "reference_gas_rate_m3_h": 4600,
        "reference_oil_rate_m3_h": 1.8,
        "reference_water_rate_m3_h": 0.6,
    },
    {
        "equipment_id": "WELL-003",
        "equipment_type": "well",
        "initial_tubing_pressure_kpa": 5400,
        "initial_casing_pressure_kpa": 5000,
        "initial_temperature_c": 68,
        "initial_choke_position_pct": 65,
        "downstream_pressure_kpa": 2700,
        "reference_gas_rate_m3_h": 5200,
        "reference_oil_rate_m3_h": 1.9,
        "reference_water_rate_m3_h": 0.3,
    },
]

COMPRESSORS = [
    {
        "equipment_id": "COMP-001",
        "equipment_type": "compressor",
        "initial_suction_pressure_kpa": 4000,
        "initial_discharge_pressure_kpa": 6500,
        "max_gas_flow_m3_h": 15000,
    },
]
# =====================================================
# 3. SCADA tag defintions
# =====================================================

TAG_DEFINITIONS = {
    "tubing_pressure": {
        "unit": "kpa",
        "min": 0,
        "max": 15000,
        "description": "Well tubing pressure",
    },
    "casing_pressure":{
        "unit": "kpa",
        "min": 0,
        "max": 15000,
        "description": "Well casing pressure",
    },
    "choke_position": {
        "unit": "%",
        "min": 0,
        "max": 100,
        "description": "Choke valve opening",
    },
    "temperature": {
        "unit": "degC",
        "min": -20,
        "max": 150,
        "description": "Wellhead temperature",
    },
    "gas_flow_rate": {
        "unit": "m3/h",
        "min": 0,
        "max": 10000,
        "description": "Gas production rate",
    },
    "oil_flow_rate": {
        "unit": "m3/h",
        "min":0,
        "max": 100,
        "description": "Oil production rate",
    },
    "water_flow_rate": {
        "unit": "m3/h",
        "min": 0,
        "max": 100,
        "description": "Water production rate",
    },
    "suction_pressure": {
        "unit": "kpa",
        "min": 0,
        "max": 15000,
        "description": "Compressor suction pressure",
    },
    "discharge_pressure":{
        "unit": "kpa",
        "min": 0,
        "max": 20000,
        "description": "Compressor discharge pressure",
    },
}


OPERATING_EVENTS = [
    {
        "event_id": "EVT-001",
        "event_type": "choke_change",
        "equipment_id": "WELL-001",
        "timestamp": "2026-10-03 12:00:00+00:00",
        "new_choke_position_pct": 40,
        "description": "Well choke opening reduced from its normal setting.",
    },
    {
        "event_id": "EVT-002",
        "event_type": "sensor_fault",
        "equipment_id": "WELL-002",
        "tag": "tubing_pressure_kpa",
        "start_timestamp": "2026-10-05 08:00:00+00:00",
        "duration_minutes": 60,
        "fault_type": "stuck_value",
        "description": "Tubing pressure sensor becomes stuck at one value.",
    },
]


# =====================================================
# 4. Derived simulation values
# =====================================================

def get_timestamps():
    """Generate timezone-aware timestamps at the configured interval."""
    import pandas as pd

    start = pd.Timestamp(SIMULATION_CONFIG["start_time"])
    periods = (
        SIMULATION_CONFIG["duration_days"]
        * 24
        * 60
        // SIMULATION_CONFIG["sampling_interval_minutes"]
    )

    return pd.date_range(
        start=start,
        periods=periods,
        freq=f'{SIMULATION_CONFIG["sampling_interval_minutes"]}min',
    )


def validate_config():
    """Check basic configuration consistency."""
    assert SIMULATION_CONFIG["duration_days"] > 0
    assert SIMULATION_CONFIG["sampling_interval_minutes"] > 0
    assert len(WELLS) == 3
    assert len(COMPRESSORS) == 1

    equipment_ids = [
        item["equipment_id"] for item in WELLS + COMPRESSORS
    ]
    assert len(equipment_ids) == len(set(equipment_ids)), (
        "Equipment IDs must be unique"
    )

    for tag, metadata in TAG_DEFINITIONS.items():
        assert metadata["min"] < metadata["max"], (
            f"Invalid range for {tag}"
        )

    return True


if __name__ == "__main__":
    validate_config()

    timestamps = get_timestamps()

    print(f"Equipment count: {len(WELLS) + len(COMPRESSORS)}")
    print(f"First timestamp: {timestamps[0]}")
    print(f"Last timestamp:  {timestamps[-1]}")
    print(f"Total samples per equipment: {len(timestamps)}")
    print(f"Number of tag definitions: {len(TAG_DEFINITIONS)}")
