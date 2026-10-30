import numpy as np
import pandas as pd

from src.config import (
    SIMULATION_CONFIG,
    WELLS,
    COMPRESSORS,
    OPERATING_EVENTS,
    get_timestamps,
    validate_config
)

from src.physics import calculate_well_rates, calculate_compressor_state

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
            for event in OPERATING_EVENTS:
                if (
                    event["event_type"] == "choke_change"
                    and event["equipment_id"] == well['equipment_id']
                    and timestamp >= pd.Timestamp(event["timestamp"])
                ):
                    choke_position = np.clip(
                        event["new_choke_position_pct"] + rng.normal(0, 0.2),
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
    df = pd.DataFrame(records)
    for compressor in COMPRESSORS:
        for timestamp in timestamps:
            # Select the well readings for this timestamp
            wells_rows = df[
                (df["timestamp"] == timestamp)
                & (df["equipment_type"] == "well")
            ]

            # Aggregate the gas flow from all connected wells.
            gas_rates = wells_rows["gas_flow_rate_m3_h"].tolist()

            state = calculate_compressor_state(
                compressor= compressor,
                gas_flow_rates_m3_h = gas_rates,
            )

            # Add small sensor noise to simulated pressure readings
            suction_pressure = (
                state["suction_pressure_kpa"] + rng.normal(0, 15)
            )

            discharge_pressure = (
                state["discharge_pressure_kpa"] + rng.normal(0, 20)
            )

            records.append({
                "timestamp": timestamp,
                "equipment_id": compressor["equipment_id"],
                "equipment_type": "compressor",
                "tubing_pressure_kpa": np.nan,
                "casing_pressure_kpa": np.nan,
                "temperature_c": np.nan,
                "choke_position_pct": np.nan,
                "gas_flow_rate_m3_h": state["gas_flow_rate_m3_h"],
                "oil_flow_rate_m3_h": np.nan,
                "water_flow_rate_m3_h": np.nan,
                "suction_pressure_kpa": round(suction_pressure, 2),
                "discharge_pressure_kpa": round(discharge_pressure, 2),
                "total_inlet_gas_flow_m3_h": state[
                    "total_inlet_gas_flow_m3_h"
                ],
                "excess_gas_flow_m3_h": state["excess_gas_flow_m3_h"],
                "capacity_utilization_pct": state[
                    "capacity_utilization_pct"
                ], 
                "capacity_exceeded": state["capacity_exceeded"],
            })
    df = pd.DataFrame(records)
    # =====================================================
    # 3. Assemble and sort the dataset
    # =====================================================

    
    # inject scheduled sensor faluts into the recorded measurements
    for event in OPERATING_EVENTS:
        if event["event_type"] != "sensor_fault":
            continue

        start = pd.Timestamp(event["start_timestamp"])
        end = start + pd.Timedelta(
            minutes = event["duration_minutes"]
        )

        mask = (
            (df["equipment_id"] == event["equipment_id"])
            & (df["timestamp"] >= start)
            & (df["timestamp"] < end)
        )

        if event["fault_type"] == "stuck_value" and mask.any():
            tag = event["tag"]

            # hold the first affected measurement constant.
            stuck_value = df.loc[mask, tag].iloc[0]
            df.loc[mask, tag] = stuck_value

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

    # print(
    #     df.loc[
    #         (df["equipment_id"] == "WELL-001")
    #         & (df["timestamp"] >= "2026-10-03 11:45:00+00:00")
    #         & (df["timestamp"] <= "2026-10-03 12:30:00+00:00"),
    #         ["timestamp", "choke_position_pct", "gas_flow_rate_m3_h"],
    #     ].to_string(index=False)
    # )

    # print(
    #     df.loc[
    #         (df["equipment_id"] == "WELL-002")
    #         & (df["timestamp"] >= "2026-10-05 08:00:00+00:00")
    #         & (df["timestamp"] < "2026-10-05 09:00:00+00:00"),
    #         ["timestamp", "tubing_pressure_kpa"],
    #     ].to_string(index=False)
    # )