import re
from collections import Counter, defaultdict
from loguru import logger

class PatternDetector:
    def __init__(self):
        self.known_patterns = {
            "harq_failures": {
                "pattern": r"HARQ.*FAIL|HARQ.*NACK|HARQ.*timeout",
                "severity": "critical",
                "layer": "L1/MAC",
                "description": "HARQ process failures detected",
                "procedures": ["HARQ", "Scheduling"],
                "actions": [
                    "Check RF link quality (RSRP, RSRQ, SINR)",
                    "Verify timing advance values",
                    "Analyze power control settings",
                    "Check for interference sources"
                ]
            },
            "rach_failures": {
                "pattern": r"RACH.*FAIL|Random Access.*timeout|Preamble.*fail",
                "severity": "critical",
                "layer": "L1",
                "description": "Random Access Channel failures",
                "procedures": ["RACH", "Initial Access"],
                "actions": [
                    "Verify PRACH configuration",
                    "Check preamble power ramping",
                    "Analyze cell load and interference",
                    "Review timing advance window"
                ]
            },
            "timing_issues": {
                "pattern": r"timing.*error|TA.*out.*range|sync.*lost|timing.*drift",
                "severity": "warning",
                "layer": "L1",
                "description": "Timing synchronization issues",
                "procedures": ["Timing Advance", "Synchronization"],
                "actions": [
                    "Check GPS/timing reference stability",
                    "Verify UE mobility patterns",
                    "Analyze propagation delays",
                    "Review timing advance procedures"
                ]
            },
            "power_control_issues": {
                "pattern": r"power.*control.*fail|TPC.*error|power.*limit",
                "severity": "warning",
                "layer": "L1",
                "description": "Power control anomalies",
                "procedures": ["Power Control", "Link Adaptation"],
                "actions": [
                    "Verify power control loop parameters",
                    "Check maximum UE transmit power",
                    "Analyze path loss compensation",
                    "Review interference scenarios"
                ]
            },
            "csi_anomalies": {
                "pattern": r"CSI.*invalid|CSI.*timeout|CQI.*out.*range",
                "severity": "warning",
                "layer": "L1",
                "description": "Channel State Information reporting issues",
                "procedures": ["CSI", "Link Adaptation"],
                "actions": [
                    "Verify CSI-RS configuration",
                    "Check CQI reporting periodicity",
                    "Analyze channel estimation quality",
                    "Review MIMO configuration"
                ]
            },
            "rlc_errors": {
                "pattern": r"RLC.*error|RLC.*timeout|AMD.*fail",
                "severity": "warning",
                "layer": "L2",
                "description": "RLC layer processing errors",
                "procedures": ["RLC", "ARQ"],
                "actions": [
                    "Check RLC buffer status",
                    "Verify RLC configuration parameters",
                    "Analyze ARQ procedures",
                    "Review bearer QoS settings"
                ]
            }
        }
    
    def analyze(self, parsed_logs: dict) -> list:
        """
        Analyze parsed logs for known issue patterns
        """
        logger.info("[PatternDetector] Analyzing logs for known patterns")
        
        detected_issues = []
        entries = parsed_logs.get("entries", [])
        
        if not entries:
            return detected_issues
        
        # Analyze each known pattern
        for pattern_name, pattern_info in self.known_patterns.items():
            matches = self.find_pattern_matches(entries, pattern_info["pattern"])
            
            if matches:
                confidence = self.calculate_confidence(matches, len(entries))
                
                issue = {
                    "pattern_name": pattern_name,
                    "severity": pattern_info["severity"],
                    "layer": pattern_info["layer"],
                    "description": pattern_info["description"],
                    "procedures": pattern_info["procedures"],
                    "actions": pattern_info["actions"],
                    "confidence": confidence,
                    "match_count": len(matches),
                    "sample_messages": matches[:3],  # First 3 matches as samples
                    "timestamps": [match.get("timestamp") for match in matches[:5]]
                }
                
                detected_issues.append(issue)
        
        # Analyze frequency patterns
        frequency_issues = self.analyze_frequency_patterns(entries)
        detected_issues.extend(frequency_issues)
        
        # Sort by severity and confidence
        detected_issues.sort(key=lambda x: (
            {"critical": 3, "warning": 2, "info": 1}.get(x["severity"], 0),
            x["confidence"]
        ), reverse=True)
        
        return detected_issues
    
    def find_pattern_matches(self, entries: list, pattern: str) -> list:
        """
        Find entries matching a specific pattern
        """
        matches = []
        compiled_pattern = re.compile(pattern, re.IGNORECASE)
        
        for entry in entries:
            message = entry.get("message", "") + " " + entry.get("raw_line", "")
            if compiled_pattern.search(message):
                matches.append(entry)
        
        return matches
    
    def calculate_confidence(self, matches: list, total_entries: int) -> float:
        """
        Calculate confidence score based on match frequency
        """
        if total_entries == 0:
            return 0.0
        
        match_ratio = len(matches) / total_entries
        
        # Confidence scoring
        if match_ratio > 0.1:  # More than 10% of logs
            return 0.9
        elif match_ratio > 0.05:  # More than 5% of logs
            return 0.7
        elif match_ratio > 0.01:  # More than 1% of logs
            return 0.5
        else:
            return 0.3
    
    def analyze_frequency_patterns(self, entries: list) -> list:
        """
        Analyze patterns based on message frequency and timing
        """
        frequency_issues = []
        
        # Count message types
        message_counter = Counter()
        for entry in entries:
            message = entry.get("message", "")
            # Extract key terms for frequency analysis
            key_terms = re.findall(r'\b(?:ERROR|FAIL|TIMEOUT|RETRANS|NACK)\b', message, re.IGNORECASE)
            for term in key_terms:
                message_counter[term.upper()] += 1
        
        # Detect high-frequency issues
        total_entries = len(entries)
        for term, count in message_counter.items():
            if count > total_entries * 0.05:  # More than 5% frequency
                frequency_issues.append({
                    "pattern_name": f"high_frequency_{term.lower()}",
                    "severity": "warning",
                    "layer": "Unknown",
                    "description": f"High frequency of {term} messages detected",
                    "procedures": ["General"],
                    "actions": [f"Investigate root cause of frequent {term} messages"],
                    "confidence": min(0.9, count / total_entries * 10),
                    "match_count": count,
                    "sample_messages": [],
                    "timestamps": []
                })
        
        return frequency_issues
