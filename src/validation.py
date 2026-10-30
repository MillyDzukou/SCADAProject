import pandas as pd

from src.config import TAG_DEFINITIONS, SIMULATION_CONFIG, get_timestamps

# Fields expected in every record, even when a sensor does not apply
# to that equipment type. Non-applicable fields may be NaN.

COMMON_COLUMNS = [  
    "timestamp",
    "equipment_id",
    "equipment_type",
]

EQUIPMENT_TAGS = {
    "well": [
        "tubing_pressure_kpa",
        "casing_pressure_kpa",
        "temperature_c",
        "choke_position_pct",
        "gas_flow_rate_m3_h",
        "oil_flow_rate_m3_h",
        "water_flow_rate_m3_h",
    ],
    "compressor": [
        "suction_pressure_kpa",
        "discharge_pressure_kpa",
        "gas_flow_rate_m3_h",
    ],
}


# MaP DataFrame column names to the tag names in config.py
COLUMN_TO_TAG = {
    "tubing_pressure_kpa": "tubing_pressure",
    "casing_pressure_kpa": "casing_pressure",
    "choke_position_pct": "choke_position",
    "temperature_c": "temperature",
    "gas_flow_rate_m3_h": "gas_flow_rate",
    "oil_flow_rate_m3_h": "oil_flow_rate",
    "water_flow_rate_m3_h": "water_flow_rate",
    "suction_pressure_kpa": "suction_pressure",
    "discharge_pressure_kpa": "discharge_pressure",
}

def validate_scada_data(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Validate SCADA records without silently deleting bad rows.

    Returns:
        checked_df: input records with a data_quality_status column.
        issues_df: one row per validation issue.
    """

    checked_df = df.copy()
    issues = []

    def add_issue(mask, check, severity, message):
        """ Record an issue for every row selected ny mask """
        positions = checked_df.index[mask]
        for idx in positions:
            issues.append({
                "row_index": idx,
                "equipment_id": checked_df.at[idx, "equipment_id"]
                    if "equipment_id" in checked_df.columns else None,
                "timestamp": checked_df.at[idx, "timestamp"]
                    if "timestamp" in checked_df.columns else None,
                "check": check,
                "severity": severity,
                "message": message
            })

    #1. required columns
    required_columns = COMMON_COLUMNS + sorted(
        set(COLUMN_TO_TAG.keys())
    )

    missing_columns = [
        column for column in required_columns
        if column not in checked_df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    # 2. Parse timestamps and check for invalid values.
    parsed_timestamps = pd.to_datetime(
        checked_df["timestamp"], errors="coerce", utc= True
    )
    invalid_timestamp = parsed_timestamps.isna()
    add_issue(
        invalid_timestamp,
        "invalid_timestamp",
        "error",
        "Timestamp is missing or cannot be parsed",
    )

    checked_df["timestamp"] = parsed_timestamps

    # 3. Check missing identity fields
    for column in ["equipment_id", "equipment_type"]:
        missing = checked_df[column].isna() | (
            checked_df[column].astype("string").str.strip() ==""
        )
        add_issue(
            missing,
            f"missing_{column}",
            "error",
            f"{column} is required.",
        )

    # 4. Check duplicate readings for the same equipment and timestamp.
    valid_identity = (
        checked_df["equipment_id"].notna()
        & checked_df["timestamp"].notna()
    )
    duplicate = pd.Series(False, index=checked_df.index)
    duplicate.loc[valid_identity] = checked_df.loc[
        valid_identity
    ].duplicated(
        subset=["equipment_id", "timestamp"], keep= False
    )
    add_issue(
        duplicate,
        "duplicate_reading",
        "error",
        "Multiple records exist for the same equipment and timestamp.",
    )

    # 5. Check expected timestamp in the simulation window.
    expected = pd.DatetimeIndex(get_timestamps())
    if len(expected) > 0:
        outside_window = (
            checked_df["timestamp"].notna()
            & (
                (checked_df["timestamp"] < expected.min())
                | (checked_df["timestamp"] > expected.max())
            )
        )
        add_issue(
            outside_window,
            "timestamp_outside_window",
            "error",
            "Timestamp falls outside the configured simulation window.",
        )

        off_schedule = (
            checked_df["timestamp"].notna()
            & ~checked_df["timestamp"].isin(expected)
            & ~outside_window
        )
        add_issue(
            off_schedule,
            "timestamp_off_schedule",
            "waring",
            "Timestamp does not match the configured sampling schedule.",
        )

    # 6. Check fields that are required for each equipment type.
    known_types = set(EQUIPMENT_TAGS)
    unknown_type = ~checked_df["equipment_type"].isin(known_types)
    add_issue(
        unknown_type,
        "unknown_equipment_type",
        "error",
        "Equipment type is not configured in EQUIPMENT_TAGS",
    )

    for equipment_type, tags in EQUIPMENT_TAGS.items():
        equipment_mask = checked_df["equipment_type"] == equipment_type

        for column in tags:
            missing_value = equipment_mask & checked_df[column].isna()
            add_issue(
                missing_value,
                f"missing_{column}",
                "error",
                f"{column} is required for {equipment_type} records.",
            )

    # 7. Check numeric ranges defined in config.py
    for column, tag in COLUMN_TO_TAG.items():
        metadata = TAG_DEFINITIONS[tag]
        values = pd.to_numeric(checked_df[column], errors="coerce")

        applicable = checked_df["equipment_type"].map(
            lambda kind: column in EQUIPMENT_TAGS.get(kind, [])
        )
        invalid_numeric = applicable & checked_df[column].notna() & values.isna()
        add_issue(
            invalid_numeric,
            f"non_numeric_{column}",
            "error",
            f"{column} must contain a numeric value.",
        )

        out_of_range = applicable & values.notna() & (
            (values < metadata["min"]) | (values > metadata["max"])
        )
        add_issue(
            out_of_range,
            f"out_of_range_{column}",
            "error",
            f"{column} is outside [{metadata['min']}, {metadata['max']}].",
        )

    # 8. check physically impossible pressre ordering.
    # This is a basic consistency check, not a complete process model.
    well_mask = checked_df["equipment_type"] == "well"
    bad_well_pressure = (
        well_mask
        & checked_df["tubing_pressure_kpa"].notna()
        & checked_df["casing_pressure_kpa"].notna()
        & (
            checked_df["tubing_pressure_kpa"]
            < checked_df["casing_pressure_kpa"]
        )
    )
    add_issue(
        bad_well_pressure,
        "pressure_consistency",
        "warning",
        "Tubing pressure is lower than casing pressure; verify operation context"
    )

    issues_df = pd.DataFrame(
        issues,
        columns=[
            "row_index",
            "equipment_id",
            "timestamp",
            "check",
            "severity",
            "message",
        ],
    )

    checked_df["data_quality_status"] = "valid"
    if not issues_df.empty:
        error_rows = set(
            issues_df.loc[
                issues_df["severity"] == "error", "row_index"
            ]
        )
        warning_rows = set(
            issues_df.loc[
                issues_df["severity"] == "warning", "row_index"
            ]
        )

        checked_df.loc[
            checked_df.index.isin(warning_rows),
            "data_quality_status",
        ] = "warning"
        checked_df.loc[
            checked_df.index.isin(error_rows),
            "data_quality_status",
        ] = "invalid"

        return checked_df, issues_df




def detect_stuck_sensors(
    df: pd.DataFrame,
    consecutive_readings: int = 4,
) -> pd.DataFrame:
    """
    Detect sensor values repeated over consecutive timestamps.

    All readings belonging to a repeated sequence are flagged
    when the sequence reaches the configured threshold.
    """
    if consecutive_readings < 2:
        raise ValueError("consecutive_readings must be at least 2")

    result = df.copy()

    result["timestamp"] = pd.to_datetime(
        result["timestamp"],
        errors="coerce",
        utc=True,
    )

    result["stuck_sensor_suspected"] = False

    sensor_columns = [
        column for column in COLUMN_TO_TAG
        if column in result.columns
    ]

    expected_gap = pd.Timedelta(
        minutes=SIMULATION_CONFIG["sampling_interval_minutes"]
    )

    # Sort readings chronologically for each piece of equipment.
    result = result.sort_values(
        ["equipment_id", "timestamp"]
    )

    for column in sensor_columns:

        applicable = result["equipment_type"].map(
            lambda kind: column in EQUIPMENT_TAGS.get(kind, [])
        )

        values = pd.to_numeric(
            result[column],
            errors="coerce",
        )

        previous_values = values.groupby(
            result["equipment_id"]
        ).shift(1)

        previous_timestamps = result.groupby(
            "equipment_id"
        )["timestamp"].shift(1)

        # Check whether the reading is unchanged.
        same_value = (
            values.eq(previous_values)
            & values.notna()
            & previous_values.notna()
        )

        # Check whether the sampling interval is continuous.
        continuous_time = (
            result["timestamp"] - previous_timestamps
        ) == expected_gap

        # A new sequence starts when the value changes,
        # the timestamp has a gap, or the value is missing.
        continues_run = (
            same_value
            & continuous_time
            & applicable
        )

        new_run = ~continues_run

        # Give each sequence a unique group ID per equipment.
        run_id = new_run.groupby(
            result["equipment_id"]
        ).cumsum()

        # Calculate the total size of each sequence.
        run_length = (
            result.assign(_run_id=run_id)
            .groupby(["equipment_id", "_run_id"])["_run_id"]
            .transform("size")
        )

        # Flag every reading in a sequence that reaches
        # the required number of consecutive identical values.
        suspicious = (
            applicable
            & values.notna()
            & (run_length >= consecutive_readings)
        )

        result.loc[
            suspicious,
            "stuck_sensor_suspected",
        ] = True

    return result.sort_index()
