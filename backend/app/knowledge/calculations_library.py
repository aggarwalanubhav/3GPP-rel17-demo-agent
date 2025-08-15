import numpy as np
from typing import Dict, Any, List
from loguru import logger

class PHYCalculations:
    def __init__(self):
        self.constants = {
            "c": 3e8,  # Speed of light
            "k": 1.38e-23,  # Boltzmann constant
        }
    
    def calculate_path_loss(self, frequency_ghz: float, distance_km: float, environment: str = "urban") -> Dict[str, Any]:
        """Calculate path loss using appropriate propagation model"""
        try:
            if environment == "urban":
                # Using simplified urban model
                path_loss_db = 32.4 + 20 * np.log10(frequency_ghz) + 20 * np.log10(distance_km)
            else:
                # Free space path loss
                path_loss_db = 32.4 + 20 * np.log10(frequency_ghz) + 20 * np.log10(distance_km)
            
            return {
                "value": float(path_loss_db),
                "unit": "dB",
                "formula": "FSPL = 32.4 + 20*log10(f_GHz) + 20*log10(d_km)",
                "validation": "OK" if path_loss_db < 150 else "High path loss - check parameters",
                "notes": [f"Environment: {environment}", f"Frequency: {frequency_ghz} GHz"]
            }
        except Exception as e:
            logger.error(f"Path loss calculation error: {e}")
            return {"error": str(e)}
    
    def calculate_snr(self, signal_power_dbm: float, noise_power_dbm: float, interference_dbm: float = -100) -> Dict[str, Any]:
        """Calculate Signal-to-Noise Ratio"""
        try:
            # Convert to linear scale, calculate total noise + interference, convert back to dB
            noise_linear = 10**(noise_power_dbm/10)
            interference_linear = 10**(interference_dbm/10)
            total_noise_interference = noise_linear + interference_linear
            total_noise_dbm = 10 * np.log10(total_noise_interference)
            
            snr_db = signal_power_dbm - total_noise_dbm
            
            return {
                "value": float(snr_db),
                "unit": "dB",
                "formula": "SNR = Signal_Power - 10*log10(Noise + Interference)",
                "validation": "Good" if snr_db > 10 else "Poor" if snr_db < 0 else "Marginal",
                "notes": [f"Signal: {signal_power_dbm} dBm", f"Total N+I: {total_noise_dbm:.2f} dBm"]
            }
        except Exception as e:
            logger.error(f"SNR calculation error: {e}")
            return {"error": str(e)}
    
    def calculate_throughput(self, bandwidth_mhz: float, modulation: str, coding_rate: float, mimo_layers: int, overhead: float) -> Dict[str, Any]:
        """Calculate theoretical throughput"""
        try:
            # Modulation order mapping
            mod_order = {"QPSK": 2, "16QAM": 4, "64QAM": 6, "256QAM": 8, "1024QAM": 10}
            
            bits_per_symbol = mod_order.get(modulation.upper(), 6)
            symbols_per_second = bandwidth_mhz * 1e6 / 12  # Simplified for 12 subcarriers per RB
            
            throughput_mbps = (symbols_per_second * bits_per_symbol * coding_rate * mimo_layers * (1 - overhead)) / 1e6
            
            return {
                "value": float(throughput_mbps),
                "unit": "Mbps",
                "formula": "Throughput = BW * log2(M) * R * L * (1-OH)",
                "validation": "Theoretical maximum",
                "notes": [f"Modulation: {modulation}", f"MIMO layers: {mimo_layers}", f"Coding rate: {coding_rate}"]
            }
        except Exception as e:
            logger.error(f"Throughput calculation error: {e}")
            return {"error": str(e)}
    
    def calculate_timing_advance(self, distance_km: float, processing_delay_us: float = 0) -> Dict[str, Any]:
        """Calculate timing advance for given distance"""
        try:
            # Round trip delay calculation
            propagation_delay_us = (2 * distance_km * 1000) / self.constants["c"] * 1e6
            total_delay_us = propagation_delay_us + processing_delay_us
            
            # Convert to timing advance units (assuming 1 TA unit = 0.52 μs for NR)
            ta_units = total_delay_us / 0.52
            
            return {
                "value": float(ta_units),
                "unit": "TA units",
                "formula": "TA = (2*d/c + processing_delay) / 0.52μs",
                "validation": "OK" if ta_units < 1282 else "Exceeds maximum TA range",
                "notes": [f"Distance: {distance_km} km", f"Propagation delay: {propagation_delay_us:.2f} μs"]
            }
        except Exception as e:
            logger.error(f"Timing advance calculation error: {e}")
            return {"error": str(e)}
    
    def validate_against_specs(self, measurement_type: str, observed_value: float, expected_range: Dict[str, float]) -> Dict[str, Any]:
        """Validate measurements against 3GPP specifications"""
        try:
            min_val = expected_range.get("min", float('-inf'))
            max_val = expected_range.get("max", float('inf'))
            typical_val = expected_range.get("typical", (min_val + max_val) / 2)
            
            if min_val <= observed_value <= max_val:
                status = "PASS"
                deviation = 0.0
            else:
                status = "FAIL"
                if observed_value < min_val:
                    deviation = observed_value - min_val
                else:
                    deviation = observed_value - max_val
            
            # Generate recommendations
            recommendations = []
            if status == "FAIL":
                if measurement_type.upper() == "RSRP" and observed_value < min_val:
                    recommendations = ["Check antenna alignment", "Verify cable connections", "Analyze interference"]
                elif measurement_type.upper() == "SINR" and observed_value < min_val:
                    recommendations = ["Check interference sources", "Optimize power control", "Verify channel quality"]
            
            return {
                "status": status,
                "deviation": float(deviation),
                "spec_reference": f"3GPP specification for {measurement_type}",
                "recommendations": recommendations
            }
        except Exception as e:
            logger.error(f"Validation error: {e}")
            return {"error": str(e)}
