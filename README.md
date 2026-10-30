# How to run the test

python -m test pytest -q

# SCADA Pipeline Monitoring and Data Quality Simulation

## 1. Project Overview

This project is a Python-based simulation of a simplified oil and gas production monitoring system inspired by industrial SCADA (Supervisory Control and Data Acquisition) environments.

It simulates operational measurements from three production wells and one gas compressor, generates time-series data, introduces operating events and sensor faults, and performs automated data quality checks.

The objective is to demonstrate how Python can be used to simulate industrial equipment data, monitor operating conditions, identify suspicious sensor readings, and generate visual reports.

The project focuses on four main areas:

- **Industrial process simulation:** Generate synthetic operating measurements for production wells and a gas compressor.
- **Data ingestion and validation:** Process SCADA-like datasets and identify missing, invalid, duplicated, or inconsistent measurements.
- **Anomaly and sensor fault detection:** Identify suspicious sensor behavior, including repeated measurements that may indicate a stuck sensor.
- **Monitoring and reporting:** Visualize operating parameters and export datasets and data quality reports.

All measurements are simulated. The simplified physics calculations are intended for demonstration and are not substitutes for validated engineering models or operational SCADA systems.

---

## 2. Project Objectives

The main objectives are to:

1. Simulate time-series measurements from oil and gas production equipment.
2. Model simplified relationships between tubing pressure, choke position, and production rates.
3. Simulate compressor operating conditions using aggregated well gas production.
4. Introduce operating events, including choke adjustments and sensor faults.
5. Validate incoming measurements against predefined data quality rules.
6. Detect potentially stuck sensors through repeated consecutive readings.
7. Generate visualizations of well and compressor operating parameters.
8. Export simulation results and data quality reports for further analysis.

---

## 3. System Architecture

The application follows a modular Python architecture. Each module is responsible for a specific part of the simulation and data processing workflow.

```text
                  SCADA SIMULATION
                         |
                         v
                  Configuration
                    config.py
                         |
                         v
                  Data Simulation
                   simulator.py
                         |
             +-----------+-----------+
             |                       |
             v                       v
        Production Wells         Compressor
        - Pressure               - Suction pressure
        - Temperature            - Discharge pressure
        - Choke position         - Gas flow
        - Production rates       - Capacity utilization
             |                       |
             +-----------+-----------+
                         |
                         v
                 Synthetic SCADA Data
                         |
                         v
                 Data Validation
                  validation.py
                         |
             +-----------+-----------+
             |                       |
             v                       v
       Data Quality Checks     Stuck Sensor Detection
             |                       |
             +-----------+-----------+
                         |
                         v
                 Validated Dataset
                         |
             +-----------+-----------+
             |                       |
             v                       v
       Visualization             Export
      visualization.py          exporter.py
             |                       |
             v                       v
         PNG Charts             CSV Reports
```

---

## 4. Project Structure

```text
SCADA pipeline anomaly/
│
├── main.py
│
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── physics.py
│   ├── simulator.py
│   ├── validation.py
│   ├── ingestion.py
│   ├── visualization.py
│   └── exporter.py
│
├── tests/
│   ├── test_physics.py
│   ├── test_compressor.py
│   ├── test_validation.py
│   ├── test_ingestion.py
│   └── test_simulator.py
│
├── output/
│   ├── data/
│   ├── reports/
│   └── charts/
│
├── requirements.txt
│
└── README.md
```

### Module descriptions

| File               | Responsibility                                                                            |
| ------------------ | ----------------------------------------------------------------------------------------- |
| `main.py`          | Application entry point; coordinates the complete workflow.                               |
| `config.py`        | Defines equipment parameters, simulation settings, tag definitions, and operating events. |
| `physics.py`       | Implements simplified production rate and compressor calculations.                        |
| `simulator.py`     | Generates synthetic time-series measurements for wells and compressors.                   |
| `validation.py`    | Validates measurements and identifies potential sensor faults.                            |
| `ingestion.py`     | Reads external SCADA-like CSV files and passes them through validation.                   |
| `visualization.py` | Generates charts for well production, pressure, and compressor performance.               |
| `exporter.py`      | Exports simulation data and data quality reports.                                         |
| `tests/`           | Contains automated tests for the main components.                                         |

---

## 5. How the Application Works

The application follows a sequence of processing steps.

### Step 1: Configuration

The `config.py` module defines the simulation environment.

It contains:

- Simulation start time and duration.
- Sampling interval.
- Random seed for reproducibility.
- Production well configurations.
- Compressor configuration.
- SCADA tag definitions and acceptable measurement ranges.
- Operating events and sensor fault scenarios.

The current simulation uses:

- Three production wells.
- One gas compressor.
- Seven days of simulated operation.
- A 15-minute sampling interval.
- UTC timestamps.

This produces 672 measurements per piece of equipment.

### Step 2: Production simulation

The `simulator.py` module generates synthetic measurements for each production well.

The simulated parameters include:

| Parameter             | Unit |
| --------------------- | ---- |
| Tubing pressure       | kPa  |
| Casing pressure       | kPa  |
| Temperature           | °C   |
| Choke position        | %    |
| Gas production rate   | m³/h |
| Oil production rate   | m³/h |
| Water production rate | m³/h |

Random variations are introduced to represent normal fluctuations in measurements.

The simulator uses a fixed random seed to make the generated dataset reproducible.

### Step 3: Simplified production physics

The `physics.py` module calculates production rates using a simplified relationship between pressure drawdown and choke position.

The model considers:

- Tubing pressure.
- Downstream pressure.
- Reference pressure.
- Choke position.
- Reference production rates.

The simplified production relationship is:

\[
Q = Q\_{ref} \times F_p \times F_c
\]

Where:

- \(Q\) is the calculated production rate.
- \(Q\_{ref}\) is the reference production rate.
- \(F_p\) is the pressure-related factor.
- \(F_c\) is the choke-related factor.

The model is illustrative and does not represent a validated multiphase production correlation.

### Step 4: Compressor simulation

The simulator aggregates gas production from the three wells at each timestamp and uses the total inlet gas flow to calculate the compressor operating state.

The compressor measurements include:

- Total inlet gas flow.
- Processed gas flow.
- Excess gas flow.
- Suction pressure.
- Discharge pressure.
- Capacity utilization.
- Capacity exceeded status.

The compressor model uses a simplified capacity calculation:

\[
Q*{processed} = \min(Q*{inlet}, Q\_{max})
\]

Where:

- \(Q\_{inlet}\) is the total gas flow entering the compressor.
- \(Q\_{max}\) is the configured compressor capacity.
- \(Q\_{processed}\) is the simulated processed flow.

This provides a basic way to demonstrate equipment capacity monitoring.

The pressure calculations are simplified illustrative relationships, not compressor performance-map or thermodynamic calculations.

### Step 5: Operating events and sensor faults

The simulator introduces selected events to demonstrate how operating changes and faulty measurements affect the dataset.

**Choke adjustment**

A choke position change is introduced for WELL-001. The simulator applies the new choke setting and calculates the resulting production rates.

**Sensor fault**

A stuck-value sensor fault is introduced for WELL-002.

During the configured fault period, the tubing pressure measurement remains constant rather than reflecting normal measurement variation.

This allows the validation module to demonstrate the detection of suspicious repeated readings.

### Step 6: Data validation and quality checks

The `validation.py` module checks the generated or ingested dataset.

The validation process includes:

- Missing required measurements.
- Invalid or missing timestamps.
- Duplicate equipment and timestamp combinations.
- Unknown equipment identifiers or types.
- Measurements outside configured tag ranges.
- Invalid numeric values.
- Unexpected sampling intervals.
- Basic pressure consistency checks.

Each identified issue is recorded with information such as:

- Row index.
- Equipment identifier.
- Timestamp.
- Validation check.
- Severity.
- Description.

The dataset also receives a data quality status:

- `valid`
- `warning`
- `invalid`

**Stuck sensor detection**

The application also checks for consecutive identical sensor readings.

When a sensor produces the same value for a configured number of consecutive measurements, it is flagged as potentially stuck.

This is a basic rule-based detection method. Repeated readings alone do not prove a sensor failure because stable operating conditions can also produce unchanged values.

### Step 7: Visualization

The `visualization.py` module generates charts to help interpret the simulated operating data.

The visualizations include:

**Production well monitoring**

- Tubing and casing pressure trends.
- Gas production trends.

**Compressor monitoring**

- Suction and discharge pressure trends.
- Compressor capacity utilization.

The charts are saved as PNG files in:

```text
output/charts/
```

### Step 8: Data export

The `exporter.py` module exports the generated and validated data.

Expected output files include:

```text
output/
│
├── data/
│   ├── raw_scada_data.csv
│   └── validated_scada_data.csv
│
├── reports/
│   ├── data_quality_issues.csv
│   └── data_quality_summary.csv
│
└── charts/
    ├── well_pressures.png
    ├── well_production.png
    ├── compressor_pressures.png
    └── compressor_capacity.png
```

The exact filenames depend on the implementation in `exporter.py` and `visualization.py`.

---

## 6. Technologies Used

| Technology | Purpose                                      |
| ---------- | -------------------------------------------- |
| Python     | Main programming language                    |
| NumPy      | Numerical calculations and random variations |
| Pandas     | Time-series data management and validation   |
| Matplotlib | Data visualization                           |
| Pytest     | Automated testing                            |

---

## 7. Installation and Setup

### Prerequisites

Install the following:

- Python 3.10 or later.
- Git (optional, for version control).
- A code editor such as Visual Studio Code.

### Step 1: Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Navigate into the project directory:

```bash
cd "SCADA pipeline anomaly"
```

If you downloaded the project instead, open a terminal in the project root.

### Step 2: Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If you use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

If you do not have a `requirements.txt` file yet, create one containing:

```text
numpy
pandas
matplotlib
pytest
```

Then install:

```bash
pip install -r requirements.txt
```

---

## 8. Running the Application

Run the application from the project root directory:

```bash
python main.py
```

The application will:

1. Generate synthetic well and compressor measurements.
2. Apply the configured operating events and sensor fault.
3. Validate the generated dataset.
4. Detect potentially stuck sensors.
5. Export CSV datasets and quality reports.
6. Generate monitoring charts.

The generated files are stored in the `output/` directory.

---

## 9. Running the Tests

The project uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -q
```

To run tests for a specific module:

```bash
python -m pytest tests/test_physics.py -v
```

```bash
python -m pytest tests/test_compressor.py -v
```

```bash
python -m pytest tests/test_validation.py -v
```

```bash
python -m pytest tests/test_simulator.py -v
```

The tests cover the main simulation calculations, compressor behavior, data validation, ingestion, and reproducibility.

---

## 10. Example Data Workflow

The project can also be used to process an existing CSV dataset through the ingestion module.

Example:

```python
from src.ingestion import ingest_scada_csv

validated_df, issues_df = ingest_scada_csv(
    "input/scada_data.csv"
)

print(validated_df.head())
print(issues_df.head())
```

The input CSV must contain the required columns expected by the validation module.

This demonstrates how the validation pipeline can be reused independently of the synthetic data generator.

---

## 11. Current Scope and Limitations

This project is a simplified educational simulation, not a complete industrial SCADA implementation.

Current limitations include:

- Synthetic rather than real SCADA measurements.
- Simplified production and compressor calculations.
- Rule-based data quality and stuck-sensor detection.
- No direct connection to PLCs, RTUs, historians, or industrial communication protocols.
- No real-time data streaming or supervisory control.
- No machine-learning-based anomaly detection.

The project focuses on demonstrating the foundations of industrial time-series data simulation, monitoring, validation, and reporting.

---

## 12. Potential Future Improvements

Possible extensions include:

- Integrating a time-series database such as InfluxDB.
- Implementing real-time data ingestion using MQTT or Apache Kafka.
- Building an interactive monitoring dashboard using Streamlit.
- Adding equipment-level alarm and event management.
- Implementing statistical anomaly detection.
- Exploring machine learning for abnormal operating pattern detection.
- Adding more realistic process models and equipment constraints.
- Introducing a simulated SCADA historian and tag management layer.

---

## 13. Author

**Milly Dzukou**

Software Engineering Graduate Student  
University of Calgary

Interests: Software Engineering, Python, Data Engineering, Industrial Automation, SCADA Systems, and Energy Technology.
