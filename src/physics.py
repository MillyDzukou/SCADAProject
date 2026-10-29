import numpy as np

def calculate_well_rates(well: dict,
                         tubing_pressure_kpa: float,
                         choke_position_pct: float,
                         ) -> dict:
    """
    Estimate synthetic gas, oil, and water production rates.
    
    This simplified model assumes production increases with 
    choke opening and pressure drawdown. 

    It is not a validated engineering flow correlation.
    """

    downstream_pressure = well["downstream_pressure_kpa"]
    reference_pressure = well["initial_tubing_pressure_kpa"]
    reference_choke = well["initial_choke_position_pct"]

    # No positive pressure drawdown means no production in this model
    pressure_drawdown = max(
        tubing_pressure_kpa - downstream_pressure, 0.0
    )

    reference_drawdown = max(reference_pressure - downstream_pressure, 1.0
    )

    # Normalize choke position to its initial operating position.
    choke_factor = (
        np.clip(choke_position_pct, 0, 100)
        / max(reference_choke, 1.0)
    )

    # Simplified pressure relationship.
    pressure_factor = np.sqrt(
        pressure_drawdown / reference_drawdown
    )

    # Combined multiplier relative to the reference operating point.
    production_factor = choke_factor * pressure_factor

    # Apply a configurable simulation bound to prevent extreme rates.
    production_factor = np.clip(production_factor, 0.0, 1.5)

    return {
        "gas_flow_rate_m3_h": (
            well["reference_gas_rate_m3_h"] * production_factor
        ),
        "oil_flow_rate_m3_h": (
            well["reference_oil_rate_m3_h"] * production_factor
        ),
        "water_flow_rate_m3_h": (
            well["reference_water_rate_m3_h"] * production_factor
        )
    }