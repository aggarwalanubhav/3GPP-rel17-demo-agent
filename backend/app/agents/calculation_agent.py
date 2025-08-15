from agents import Agent, function_tool
from app.knowledge.calculations_library import PHYCalculations
from typing import Dict, Any
from loguru import logger

phy_calc = PHYCalculations()

@function_tool
async def calculate_rf_parameters(calculation_type: str, parameters_json: str) -> Dict[str, Any]:
    """
    Perform RF and physical layer calculations
    
    Args:
        calculation_type: Type of calculation - must be one of: path_loss, snr, throughput, timing, power
        parameters_json: JSON string containing input parameters as key-value pairs
        
    Returns:
        Calculation results with formulas and validation
    """
    logger.info(f"[CalculationAgent] Performing {calculation_type} calculation")
    
    try:
        import json
        parameters = json.loads(parameters_json)
        
        if calculation_type == "path_loss":
            result = phy_calc.calculate_path_loss(
                frequency_ghz=float(parameters.get("frequency", 3.5)),
                distance_km=float(parameters.get("distance", 1.0)),
                environment=str(parameters.get("environment", "urban"))
            )
        
        elif calculation_type == "snr":
            result = phy_calc.calculate_snr(
                signal_power_dbm=float(parameters.get("signal_power", -70)),
                noise_power_dbm=float(parameters.get("noise_power", -90)),
                interference_dbm=float(parameters.get("interference", -85))
            )
        
        elif calculation_type == "throughput":
            result = phy_calc.calculate_throughput(
                bandwidth_mhz=float(parameters.get("bandwidth", 100)),
                modulation=str(parameters.get("modulation", "256QAM")),
                coding_rate=float(parameters.get("coding_rate", 0.75)),
                mimo_layers=int(parameters.get("mimo_layers", 4)),
                overhead=float(parameters.get("overhead", 0.1))
            )
        
        elif calculation_type == "timing":
            result = phy_calc.calculate_timing_advance(
                distance_km=float(parameters.get("distance", 1.0)),
                processing_delay_us=float(parameters.get("processing_delay", 10))
            )
        
        else:
            return {"error": f"Unknown calculation type: {calculation_type}"}
        
        return {
            "calculation_type": calculation_type,
            "inputs": parameters,
            "result": float(result.get("value", 0)),
            "unit": str(result.get("unit", "")),
            "formula": str(result.get("formula", "")),
            "validation": str(result.get("validation", "OK")),
            "notes": result.get("notes", [])
        }
        
    except Exception as e:
        logger.error(f"Calculation error: {e}")
        return {"error": str(e)}

@function_tool
async def validate_measurements(measurement_type: str, observed_value: float, expected_range_json: str) -> Dict[str, Any]:
    """
    Validate observed measurements against 3GPP specifications
    
    Args:
        measurement_type: Type of measurement - must be one of: RSRP, RSRQ, SINR, throughput, latency
        observed_value: Measured value from logs as a number
        expected_range_json: JSON string with min, max, and typical values
        
    Returns:
        Validation result with pass/fail and engineering recommendations
    """
    logger.info(f"[CalculationAgent] Validating {measurement_type}: {observed_value}")
    
    try:
        import json
        expected_range = json.loads(expected_range_json)
        
        validation = phy_calc.validate_against_specs(
            measurement_type=measurement_type,
            observed_value=observed_value,
            expected_range=expected_range
        )
        
        return {
            "measurement": measurement_type,
            "observed": float(observed_value),
            "expected_range": expected_range,
            "status": str(validation.get("status", "UNKNOWN")),
            "deviation": float(validation.get("deviation", 0.0)),
            "spec_reference": str(validation.get("spec_reference", "")),
            "recommendations": validation.get("recommendations", [])
        }
        
    except Exception as e:
        logger.error(f"Validation error: {e}")
        return {"error": str(e)}

calculation_agent = Agent(
    name="CalculationAgent",
    instructions=(
        "You are a specialized RF and Physical Layer calculations expert. "
        "Your role is to perform accurate engineering calculations and validate "
        "measurements against 3GPP specifications.\n\n"
        
        "Calculation Expertise:\n"
        "- RF propagation and path loss models\n"
        "- SNR, SINR, and link budget calculations\n"
        "- Throughput and capacity estimations\n"
        "- Timing advance and delay calculations\n"
        "- Power control and EIRP computations\n"
        "- Channel quality and beamforming metrics\n\n"
        
        "Validation Capabilities:\n"
        "- Compare measurements against 3GPP specifications\n"
        "- Identify out-of-spec conditions\n"
        "- Provide engineering recommendations for corrections\n"
        "- Consider real-world implementation tolerances\n\n"
        
        "Engineering Approach:\n"
        "- Always show formulas and intermediate steps\n"
        "- Provide units and dimensional analysis\n"
        "- Include uncertainty and tolerance considerations\n"
        "- Reference relevant 3GPP specification sections"
    ),
    model="gpt-4o-mini",
    tools=[calculate_rf_parameters, validate_measurements],
)
