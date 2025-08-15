import re
import numpy as np
from collections import defaultdict
from loguru import logger

class MetricsExtractor:
    def __init__(self):
        self.metric_patterns = {
            "rf": {
                "rsrp": r"RSRP[:\s=]+(-?\d+\.?\d*)",
                "rsrq": r"RSRQ[:\s=]+(-?\d+\.?\d*)",
                "sinr": r"SINR[:\s=]+(-?\d+\.?\d*)",
                "rssi": r"RSSI[:\s=]+(-?\d+\.?\d*)"
            },
            "timing": {
                "timing_advance": r"TA[:\s=]+(\d+\.?\d*)",
                "rtt": r"RTT[:\s=]+(\d+\.?\d*)",
                "latency": r"latency[:\s=]+(\d+\.?\d*)"
            },
            "throughput": {
                "dl_throughput": r"DL.*throughput[:\s=]+(\d+\.?\d*)",
                "ul_throughput": r"UL.*throughput[:\s=]+(\d+\.?\d*)",
                "total_throughput": r"(?:total|aggregate).*throughput[:\s=]+(\d+\.?\d*)"
            },
            "errors": {
                "bler": r"BLER[:\s=]+(\d+\.?\d*)",
                "fer": r"FER[:\s=]+(\d+\.?\d*)",
                "retransmission_rate": r"retrans.*rate[:\s=]+(\d+\.?\d*)",
                "crc_errors": r"CRC.*error[:\s=]+(\d+)"
            },
            "power": {
                "tx_power": r"TX.*power[:\s=]+(-?\d+\.?\d*)",
                "rx_power": r"RX.*power[:\s=]+(-?\d+\.?\d*)",
                "eirp": r"EIRP[:\s=]+(-?\d+\.?\d*)"
            },
            "channel": {
                "cqi": r"CQI[:\s=]+(\d+)",
                "ri": r"RI[:\s=]+(\d+)",
                "pmi": r"PMI[:\s=]+(\d+)",
                "mcs": r"MCS[:\s=]+(\d+)"
            }
        }
    
    def extract_all(self, parsed_logs: dict) -> dict:
        """
        Extract all metrics from parsed logs
        """
        logger.info("[MetricsExtractor] Extracting metrics from logs")
        
        entries = parsed_logs.get("entries", [])
        if not entries:
            return {}
        
        extracted_metrics = {}
        
        for category, patterns in self.metric_patterns.items():
            extracted_metrics[category] = self.extract_category_metrics(entries, patterns)
        
        # Calculate statistics for each metric
        for category in extracted_metrics:
            for metric_name in extracted_metrics[category]:
                values = extracted_metrics[category][metric_name]["values"]
                if values:
                    extracted_metrics[category][metric_name]["statistics"] = self.calculate_statistics(values)
        
        return extracted_metrics
    
    def extract_category_metrics(self, entries: list, patterns: dict) -> dict:
        """
        Extract metrics for a specific category
        """
        category_metrics = {}
        
        for metric_name, pattern in patterns.items():
            values = []
            timestamps = []
            
            compiled_pattern = re.compile(pattern, re.IGNORECASE)
            
            for entry in entries:
                message = entry.get("message", "") + " " + entry.get("raw_line", "")
                matches = compiled_pattern.findall(message)
                
                for match in matches:
                    try:
                        value = float(match)
                        values.append(value)
                        timestamps.append(entry.get("timestamp"))
                    except ValueError:
                        continue
            
            if values:
                category_metrics[metric_name] = {
                    "values": values,
                    "timestamps": timestamps,
                    "count": len(values)
                }
        
        return category_metrics
    
    def calculate_statistics(self, values: list) -> dict:
        """
        Calculate statistical metrics for extracted values
        """
        if not values:
            return {}
        
        values_array = np.array(values)
        
        statistics = {
            "mean": float(np.mean(values_array)),
            "median": float(np.median(values_array)),
            "std": float(np.std(values_array)),
            "min": float(np.min(values_array)),
            "max": float(np.max(values_array)),
            "p5": float(np.percentile(values_array, 5)),
            "p95": float(np.percentile(values_array, 95)),
            "count": len(values)
        }
        
        # Add trend analysis (simplified)
        if len(values) > 1:
            statistics["trend"] = self.calculate_trend(values)
        
        return statistics
    
    def calculate_trend(self, values: list) -> str:
        """
        Calculate trend direction for time series data
        """
        if len(values) < 2:
            return "insufficient_data"
        
        # Simple linear regression slope
        x = np.arange(len(values))
        y = np.array(values)
        
        # Calculate slope
        slope = np.polyfit(x, y, 1)[0]
        
        if abs(slope) < 0.01:  # Threshold for stable
            return "stable"
        elif slope > 0:
            return "increasing"
        else:
            return "decreasing"
    
    def extract_custom_metrics(self, entries: list, custom_patterns: dict) -> dict:
        """
        Extract metrics using custom user-defined patterns
        """
        logger.info("[MetricsExtractor] Extracting custom metrics")
        
        custom_metrics = {}
        
        for metric_name, pattern in custom_patterns.items():
            values = []
            compiled_pattern = re.compile(pattern, re.IGNORECASE)
            
            for entry in entries:
                message = entry.get("message", "")
                matches = compiled_pattern.findall(message)
                
                for match in matches:
                    try:
                        values.append(float(match))
                    except ValueError:
                        continue
            
            if values:
                custom_metrics[metric_name] = {
                    "values": values,
                    "statistics": self.calculate_statistics(values)
                }
        
        return custom_metrics
