
# main.py

from src.simulator import generate_baseline_data
from src.validation import (
    validate_scada_data,
    detect_stuck_sensors,
)
from src.visualization import generate_all_charts
from src.exporter import export_simulation_data


def main():
    print("Starting SCADA simulation...")

    # 1. Generate simulated readings.
    raw_df = generate_baseline_data()

    print(f"Generated {len(raw_df)} records.")

    # 2. Validate the generated data.
    validated_df, issues_df = validate_scada_data(raw_df)

    # 3. Detect suspected stuck sensors.
    validated_df = detect_stuck_sensors(validated_df)

    # 4. Export simulation data and reports.
    export_simulation_data(
        raw_df=raw_df,
        validated_df=validated_df,
        issues_df=issues_df,
    )

    # 5. Generate trend charts.
    generate_all_charts(validated_df)

    # 6. Display a summary.
    print("\n--- SCADA Simulation Summary ---")
    print(f"Total records: {len(validated_df)}")

    print("\nData quality:")
    print(validated_df["data_quality_status"].value_counts())

    print(
        "\nSuspected stuck-sensor records:",
        int(validated_df["stuck_sensor_suspected"].sum()),
    )

    print(f"\nTotal validation issues: {len(issues_df)}")
    print("\nSimulation completed.")


if __name__ == "__main__":
    main()
