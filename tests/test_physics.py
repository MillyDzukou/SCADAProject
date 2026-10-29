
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

