
import pandas as pd

from src.validation import validate_scada_data, detect_stuck_sensors


def test_duplicate_readings_are_flagged():
    df = pd.DataFrame({
        "timestamp": [
            "2026-10-01 00:00:00+00:00",
            "2026-10-01 00:00:00+00:00",
        ],
        "equipment_id": ["WELL-001", "WELL-001"],
        "equipment_type": ["well", "well"],
        "tubing_pressure_kpa": [5200, 5200],
        "casing_pressure_kpa": [4800, 4800],
        "temperature_c": [65, 65],
        "choke_position_pct": [60, 60],
        "gas_flow_rate_m3_h": [5000, 5000],
        "oil_flow_rate_m3_h": [2, 2],
        "water_flow_rate_m3_h": [0.8, 0.8],
        "suction_pressure_kpa": [float("nan")] * 2,
        "discharge_pressure_kpa": [float("nan")] * 2,
    })

    checked, issues = validate_scada_data(df)

    assert (issues["check"] == "duplicate_reading").any()
    assert (checked["data_quality_status"] == "invalid").all()


def test_stuck_sensor_detection():
    df = pd.DataFrame({
        "timestamp": pd.date_range(
            "2026-10-01 00:00:00",
            periods=4,
            freq="15min",
            tz="UTC",
        ),
        "equipment_id": ["WELL-001"] * 4,
        "equipment_type": ["well"] * 4,
        "tubing_pressure_kpa": [5200] * 4,
    })

    result = detect_stuck_sensors(df, consecutive_readings=4)

    assert result["stuck_sensor_suspected"].all()
