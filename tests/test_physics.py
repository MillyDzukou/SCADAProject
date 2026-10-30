
from src.config import WELLS
from src.physics import calculate_well_rates


def test_reference_conditions():
    well = WELLS[0]

    rates = calculate_well_rates(
        well,
        tubing_pressure_kpa=well["initial_tubing_pressure_kpa"],
        choke_position_pct=well["initial_choke_position_pct"],
    )

    assert abs(rates["gas_flow_rate_m3_h"]
               - well["reference_gas_rate_m3_h"]) < 1e-9


def test_closed_choke_produces_zero_flow():
    well = WELLS[0]

    rates = calculate_well_rates(
        well,
        tubing_pressure_kpa=5200,
        choke_position_pct=0,
    )

    assert rates["gas_flow_rate_m3_h"] == 0
    assert rates["oil_flow_rate_m3_h"] == 0
    assert rates["water_flow_rate_m3_h"] == 0


def test_no_pressure_drawdown_produces_zero_flow():
    well = WELLS[0]

    rates = calculate_well_rates(
        well,
        tubing_pressure_kpa=well["downstream_pressure_kpa"],
        choke_position_pct=60,
    )

    assert rates["gas_flow_rate_m3_h"] == 0

# =================================================================
# Test the compressors
# =================================================================


from src.config import COMPRESSORS
from src.physics import calculate_compressor_state


def test_compressor_aggregates_well_flow():
    compressor = COMPRESSORS[0]

    state = calculate_compressor_state(
        compressor,
        gas_flow_rates_m3_h=[2000, 3000, 4000],
    )

    assert state["total_inlet_gas_flow_m3_h"] == 9000
    assert state["gas_flow_rate_m3_h"] == 9000
    assert state["capacity_exceeded"] is False


def test_compressor_enforces_capacity():
    compressor = COMPRESSORS[0]

    state = calculate_compressor_state(
        compressor,
        gas_flow_rates_m3_h=[6000, 6000, 5000],
    )

    assert state["total_inlet_gas_flow_m3_h"] == 17000
    assert state["gas_flow_rate_m3_h"] == 15000
    assert state["excess_gas_flow_m3_h"] == 2000
    assert state["capacity_utilization_pct"] == 100
    assert state["capacity_exceeded"] is True


def test_zero_flow():
    compressor = COMPRESSORS[0]

    state = calculate_compressor_state(
        compressor,
        gas_flow_rates_m3_h=[0, 0, 0],
    )

    assert state["total_inlet_gas_flow_m3_h"] == 0
    assert state["gas_flow_rate_m3_h"] == 0
    assert state["capacity_exceeded"] is False
