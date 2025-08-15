import re
import pandas as pd
from datetime import datetime
from loguru import logger
import json

class LogParser:
    def __init__(self):
        self.patterns = {
            "L1_trace": {
                "timestamp": r"(\d{4}-\d{2}-\d{2}\s\d{2}:\d{2}:\d{2}\.\d{3})",
                "level": r"(DEBUG|INFO|WARN|ERROR|FATAL)",
                "component": r"\[(.*?)\]",
                "message": r":\s*(.*)"
            },
            "MAC_debug": {
                "timestamp": r"(\d+\.\d+)",
                "ue_id": r"UE_ID:(\d+)",
                "rnti": r"RNTI:(0x[0-9A-Fa-f]+)",
                "procedure": r"(RACH|HARQ|SR|BSR|PUCCH|PUSCH|PDCCH|PDSCH)",
                "message": r"MSG:\s*(.*)"
            },
            "RRC_log": {
                "timestamp": r"(\d{2}:\d{2}:\d{2}\.\d{3})",
                "direction": r"(UL|DL)",
                "message_type": r"(RRCSetup|RRCReconfiguration|MeasurementReport)",
                "content": r"Content:\s*(.*)"
            }
        }
    
    def parse(self, log_content: str, log_format: str = "auto") -> dict:
        """
        Parse log content based on format
        """
        logger.info(f"[LogParser] Parsing logs with format: {log_format}")
        
        if log_format == "auto":
            log_format = self.detect_format(log_content)
        
        lines = log_content.strip().split('\n')
        parsed_entries = []
        
        for line in lines:
            entry = self.parse_line(line, log_format)
            if entry:
                parsed_entries.append(entry)
        
        return self.structure_parsed_data(parsed_entries)
    
    def detect_format(self, log_content: str) -> str:
        """
        Auto-detect log format based on content patterns
        """
        sample = log_content[:1000]  # First 1000 characters
        
        if "MAC_DEBUG" in sample or "RNTI:" in sample:
            return "MAC_debug"
        elif "RRCSetup" in sample or "RRCReconfiguration" in sample:
            return "RRC_log"
        else:
            return "L1_trace"
    
    def parse_line(self, line: str, log_format: str) -> dict:
        """
        Parse individual log line
        """
        if log_format not in self.patterns:
            return None
        
        patterns = self.patterns[log_format]
        entry = {"raw_line": line}
        
        for field, pattern in patterns.items():
            match = re.search(pattern, line)
            if match:
                entry[field] = match.group(1)
        
        return entry if len(entry) > 1 else None
    
    def structure_parsed_data(self, entries: list) -> dict:
        """
        Structure parsed entries into organized data
        """
        if not entries:
            return {"error": "No valid log entries found"}
        
        # Extract time range
        timestamps = [entry.get("timestamp") for entry in entries if entry.get("timestamp")]
        time_range = {
            "start": timestamps[0] if timestamps else None,
            "end": timestamps[-1] if timestamps else None,
            "total_entries": len(entries)
        }
        
        # Extract log levels
        levels = {}
        for entry in entries:
            level = entry.get("level", "Unknown")
            levels[level] = levels.get(level, 0) + 1
        
        # Extract key events
        key_events = []
        for entry in entries:
            if any(keyword in entry.get("message", "").upper() 
                  for keyword in ["ERROR", "FAIL", "TIMEOUT", "RETRANSMISSION"]):
                key_events.append({
                    "timestamp": entry.get("timestamp"),
                    "event": entry.get("message"),
                    "severity": "high"
                })
        
        # Extract measurements (simplified)
        measurements = self.extract_measurements(entries)
        
        # Extract errors and warnings
        errors_warnings = [
            entry for entry in entries 
            if entry.get("level") in ["ERROR", "WARN"]
        ]
        
        return {
            "entries": entries,
            "time_range": time_range,
            "log_levels": levels,
            "key_events": key_events[:10],  # Top 10 events
            "measurements": measurements,
            "errors_warnings": errors_warnings[:20]  # Top 20 errors/warnings
        }
    
    def extract_measurements(self, entries: list) -> dict:
        """
        Extract numerical measurements from log entries
        """
        measurements = {
            "rsrp": [],
            "rsrq": [],
            "sinr": [],
            "throughput": [],
            "timing_advance": []
        }
        
        for entry in entries:
            message = entry.get("message", "")
            
            # Extract RSRP values
            rsrp_match = re.search(r"RSRP[:\s=]+(-?\d+\.?\d*)", message, re.IGNORECASE)
            if rsrp_match:
                measurements["rsrp"].append(float(rsrp_match.group(1)))
            
            # Extract RSRQ values
            rsrq_match = re.search(r"RSRQ[:\s=]+(-?\d+\.?\d*)", message, re.IGNORECASE)
            if rsrq_match:
                measurements["rsrq"].append(float(rsrq_match.group(1)))
            
            # Extract SINR values
            sinr_match = re.search(r"SINR[:\s=]+(-?\d+\.?\d*)", message, re.IGNORECASE)
            if sinr_match:
                measurements["sinr"].append(float(sinr_match.group(1)))
            
            # Extract throughput values
            throughput_match = re.search(r"throughput[:\s=]+(\d+\.?\d*)", message, re.IGNORECASE)
            if throughput_match:
                measurements["throughput"].append(float(throughput_match.group(1)))
        
        return measurements
