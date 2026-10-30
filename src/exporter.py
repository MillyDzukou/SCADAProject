from pathlib import Path
import pandas as pd

def export_simulation_data(
        raw_df: pd.DataFrame,
        validated_df: pd.DataFrame,
        issues_df: pd.DataFrame,
        output_dir="output",
):
    output_dir = Path(output_dir)

    data_dir = output_dir / "data"
    reports_dir = output_dir/ "reports"

    data_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    # Original simulated readings
    raw_df.to_csv(
        data_dir / "raw_scada_data.csv",
        index=False,
    )

    # validated rreadings with quality flags
    validated_df.to_csv(
        data_dir / "validated_scada_data.csv",
        index = False,
    )

    # Detailed validation findings
    issues_df.to_csv(
        reports_dir / "data_quality_issues.csv",
        index = False,
    )

    # Summary of data quality
    summary = {
        "total_records": len(validated_df),
        "valid_records": int(
            (validated_df["data_quality_status"] == "valid").sum()
        ),
        "warning_records": int(
            (validated_df["data_quality_status"] == "warning").sum()
        ),
        "invalid_records": int(
            (validated_df["data_quality_status"] == "invalid").sum()
        ),
        "validation_issues": len(issues_df),
    }

    pd.DataFrame([summary]).to_csv(
        reports_dir / "data_quality_summary.csv",
        index=False,
    )

    print(f"Data exports saved to: {output_dir}")