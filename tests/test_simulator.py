
import pandas as pd

from src.simulator import generate_baseline_data
from src.config import SIMULATION_CONFIG, WELLS, COMPRESSORS


def test_simulation_generates_expected_number_of_records():
    df = generate_baseline_data()

    timestamps = (
        SIMULATION_CONFIG["duration_days"]
        * 24 * 60
        // SIMULATION_CONFIG["sampling_interval_minutes"]
    )

    equipment_count = len(WELLS) + len(COMPRESSORS)

    assert len(df) == timestamps * equipment_count


def test_simulation_has_unique_equipment_timestamps():
    df = generate_baseline_data()

    assert not df.duplicated(
        subset=["equipment_id", "timestamp"]
    ).any()


def test_well_production_rates_are_non_negative():
    df = generate_baseline_data()

    wells = df[df["equipment_type"] == "well"]

    rate_columns = [
        "gas_flow_rate_m3_h",
        "oil_flow_rate_m3_h",
        "water_flow_rate_m3_h",
    ]

    assert (wells[rate_columns] >= 0).all().all()


def test_compressor_flow_does_not_exceed_capacity():
    df = generate_baseline_data()

    compressors = df[
        df["equipment_type"] == "compressor"
    ]

    max_capacity = COMPRESSORS[0]["max_gas_flow_m3_h"]

    assert (
        compressors["gas_flow_rate_m3_h"] <= max_capacity
    ).all()


def test_simulation_is_reproducible():
    first_run = generate_baseline_data()
    second_run = generate_baseline_data()

    pd.testing.assert_frame_equal(
        first_run,
        second_run,
    )
