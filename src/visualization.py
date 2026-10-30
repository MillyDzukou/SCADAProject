from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

def plot_well_pressures(df: pd.DataFrame, output_dir: Path):
    wells = df[df["equipment_type"] == "well"]

    fig, ax = plt.subplots(figsize=(12, 5))

    for equipment_id, group in wells.groupby("equipment_id"):
        ax.plot(
            group["timestamp"],
            group["tubing_pressure_kpa"],
            label=f"{equipment_id} tubing"    
        )

    ax.set_title("Well Tubing Pressure Trends")
    ax.set_xlabel("Timestamp")
    ax.set_ylabel("Pressure (kpa)")
    ax.legend()
    ax.grid(True)
    fig.autofmt_xdate()
    fig.tight_layout()

    fig.savefig(output_dir / "well_pressures.png", dpi=150)
    plt.close(fig)


def plot_well_production(df: pd.DataFrame, output_dir: Path):
    wells = df[df["equipment_type"] == "well"]

    fig, ax = plt.subplots(figsize=(12, 5))

    for equipment_id, group in wells.groupby("equipment_id"):
        ax.plot(
            group["timestamp"],
            group["gas_flow_rate_m3_h"],
            label=equipment_id,
        )

    ax.set_title("well Gas Production Trends")
    ax.set_xlabel("Timestamp")
    ax.set_ylabel("Gas flow rate (m3/h)")
    ax.legend()
    ax.grid(True)
    fig.autofmt_xdate()
    fig.tight_layout()

    fig.savefig(output_dir / "well_production.png", dpi=150)
    plt.close(fig)


def plot_compressor_pressures(df: pd.DataFrame, output_dir: Path):
    compressors = df[df["equipment_type"] == "compressor"]

    fig, ax = plt.subplots(figsize=(12, 5))

    for equipment_id, group in compressors.groupby("equipment_id"):
        ax.plot(
            group["timestamp"],
            group["suction_pressure_kpa"],
            label=f"{equipment_id} suction",
        )
        ax.plot(
            group["timestamp"],
            group["discharge_pressure_kpa"],
            label=f"{equipment_id} discharge,"
        )

    ax.set_title("Compressor Pressure Trends")
    ax.set_xlabel("Timestamp")
    ax.set_ylabel("Pressure (kpa)")
    ax.legend()
    ax.grid(True)
    fig.autofmt_xdate()
    fig.tight_layout()

    fig.savefig(output_dir / "compressor_pressures.png", dpi=150)
    plt.close(fig)

def plot_compressor_capacity(df: pd.DataFrame, output_dir: Path):
    compressors = df[df["equipment_type"] == "compressor"]

    fig, ax = plt.subplots(figsize=(12,5))

    for equipment_id, group in compressors.groupby("equipment_id"):
        ax.plot(
            group["timestamp"],
            group["capacity_utilization_pct"],
            label=equipment_id,
        )

    ax.axhline(
        y=100,
        linestyle="--",
        label = "Maximum capacity",
    )

    ax.set_title("Compressor Capacity Utilisation")
    ax.set_xlabel("Timestamp")
    ax.set_ylabel("Capacity utilization (%)")
    ax.legend()
    ax.grid(True)
    fig.autofmt_xdate()
    fig.tight_layout()

    fig.savefig(output_dir / "compressor_capacity.png", dpi=150)
    plt.close(fig)

def generate_all_charts(df: pd.DataFrame, output_dir="output/charts"):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents= True, exist_ok=True)
    print(
    df.groupby("equipment_type").size()
    )
    plot_well_pressures(df, output_dir)
    plot_well_production(df, output_dir)
    plot_compressor_pressures(df, output_dir)
    plot_compressor_capacity(df, output_dir)

    print(f"Charts saved to: {output_dir}")