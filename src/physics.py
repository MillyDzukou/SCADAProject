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

def calculate_compressor_state(
        compressor:dict,
        gas_flow_rates_m3_h: list[float],
) -> dict:
    """
    Estimate compressor operating conditions from the combined
    gas flow of connected wells.

    This is a simplified educational model, not a real
    compressor performance correlation.
    """
    # 1. Aggregate the gas entering from all the wells.
    total_inlet_flow = sum(
        max(float(rate), 0.0)
        for rate in gas_flow_rates_m3_h
        if np.isfinite(rate)
    )

    #2. Apply the compressor's maximum capacity
    capacity = float(compressor["max_gas_flow_m3_h"])
    processed_flow = min(total_inlet_flow, capacity)

    capacity_utilization_pct = (
        processed_flow / capacity * 100 if capacity > 0 else 0.0
    )
    excess_flow = max(total_inlet_flow - capacity, 0.0)

    # 3. Estimate suction pressure
    # Higher incoming flow is assumed to raise suction pressure.
    base_suction = float(compressor["initial_suction_pressure_kpa"])
    suction_pressure = base_suction + 300.0 * (
        total_inlet_flow / capacity if capacity > 0 else 0.0
    )

    # 4. estimate discharge pressure.
    # At or below capacity, use the configured pressure increase.
    # Above capacity, assume the available pressure increase declines.
    base_discharge = float(compressor["initial_discharge_pressure_kpa"])
    base_pressure_rise = max(base_discharge - base_suction, 0.0)

    load_factor = (
        min(capacity / total_inlet_flow, 1.0)
        if total_inlet_flow > 0 and capacity > 0
        else 1.0
    )

    discharge_pressure = (
        suction_pressure + base_pressure_rise * load_factor
    )

    return {
        "total_inlet_gas_flow_m3_h": round(total_inlet_flow, 2),
        "gas_flow_rate_m3_h": round(processed_flow, 2),
        "excess_gas_flow_m3_h": round(excess_flow, 2),
        "capacity_utilization_pct": round(capacity_utilization_pct, 2),
        "capacity_exceeded": total_inlet_flow > capacity,
        "suction_pressure_kpa": round(suction_pressure, 2),
        "discharge_pressure_kpa": round(discharge_pressure, 2),
    }