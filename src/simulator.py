import numpy as np
import pandas as pd

from config import (
    SIMULATION_CONFIG,
    WELLS,
    COMPRESSORS,
    get_timestamps,
    validate_config
)

from physics import calculate_well_rates

def generate_baseline_data():
    """ Generate baseline SCADA readings for all configured equipment"""

    validate_config()

    rng = np.random.default_rng(
        SIMULATION_CONFIG["random_seed"]
    )

    timestamps = get_timestamps()
    records = []

    # =====================================================
    # 1. Generate baseline readings for each well
    # =====================================================

    for well in WELLS:
        for timestamp in timestamps:
            # Small varition around the initial operating values.
            # These are synthetic readings, not a physics model.

            tubing_pressure = (
                well["initial_tubing_pressure_kpa"]
                + rng.normal(0, 10)
            )

            casing_pressure = (
                well["initial_casing_pressure_kpa"]
                + rng.normal(0, 10)
            )

            temperature = (
                well["initial_temperature_c"]
                + rng.normal(0, 0.3)
            )

            choke_position = np.clip(
                well["initial_choke_position_pct"]
                + rng.normal(0, 0.2),
                0,
                100,
            )
            rates = calculate_well_rates(
                well=well,
                tubing_pressure_kpa=tubing_pressure,
                choke_position_pct= choke_position
            )

            records.append({
                "timestamp": timestamp,
                "equipment_id": well["equipment_id"],
                "equipment_type": "well",
                "tubing_pressure_kpa": round(tubing_pressure, 2),
                "casing_pressure_kpa": round(casing_pressure, 2),
                "temperature_c": round(temperature, 2),
                "choke_position_pct": round(choke_position,2),
                "gas_flow_rate_m3_h": round(
                    rates["gas_flow_rate_m3_h"], 2
                    ),
                "oil_flow_rate_m3_h": round(
                    rates["oil_flow_rate_m3_h"], 3
                ),
                "water_flow_rate_m3_h": round(
                    rates["water_flow_rate_m3_h"], 3
                ),
                "suction_pressure_kpa": np.nan,
                "discharge_pressure_kpa": np.nan,
            })


    # =====================================================
    # 2. Generate baseline readings for each compressor
    # =====================================================

    for compressor in COMPRESSORS:
        for timestamp in timestamps:
            suction_pressure = (
                compressor["initial_suction_pressure_kpa"]
                + rng.normal(0, 15)
            )

            discharge_pressure = (
                compressor["initial_discharge_pressure_kpa"]
                + rng.normal(0, 20)
            )

            records.append({
                "timestamp": timestamp,
                "equipment_id": compressor["equipment_id"],
                "equipment_type": "compressor",
                "tubing_pressure_kpa": np.nan,
                "casing_pressure_kpa": np.nan,
                "temperature_c": np.nan,
                "choke_position_pct": np.nan,
                "gas_flow_rate_m3_h": np.nan,
                "oil_flow_rate_m3_h": np.nan,
                "water_flow_rate_m3_h": np.nan,
                "suction_pressure_kpa": round(suction_pressure, 2),
                "discharge_pressure_kpa": round(discharge_pressure, 2),
            })

    # =====================================================
    # 3. Assemble and sort the dataset
    # =====================================================

    df = pd.DataFrame(records)

    df = df.sort_values(
        ["timestamp", "equipment_id"]
    ).reset_index(drop=True)

    return df

if __name__ == "__main__":
    df = generate_baseline_data()

    print("\nFirst 10 records:")
    print(df.head(10).to_string(index=False))

    print("\nRecords per equipment:")
    print(df.groupby("equipment_id").size())

    print("\nDataset shape:")
    print(df.shape)

    # Export the simulated baseline dataset
    df.to_csv("baseline_scada_data.csv", index=False)
    print("\nSaved baseline_scada_data.csv")