import pandas as pd

from validation import validate_scada_data, detect_stuck_sensors

def ingest_scada_csv(
        file_path: str,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Read SCADA data from CSV, validate it, and flag possible
    stuck sensors.

    Returns:
        checked_df: ingested records with quality flags.
        issues_df: validation issues that need review.
    """
    raw_df = pd.read_csv(file_path)

    check_df, issues_df = validate_scada_data(raw_df)
    check_df = detect_stuck_sensors(check_df)

    return check_df, issues_df