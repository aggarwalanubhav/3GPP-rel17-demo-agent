from agents import Agent, function_tool
from app.log_processing.log_parser import LogParser
from app.log_processing.pattern_detector import PatternDetector
from app.log_processing.metrics_extractor import MetricsExtractor
from typing import Dict, List, Any
from loguru import logger

log_parser = LogParser()
pattern_detector = PatternDetector()
metrics_extractor = MetricsExtractor()

@function_tool
async def parse_phy_logs(log_content: str, log_format: str = "auto") -> Dict[str, Any]:
    """
    Parse physical layer logs and extract structured data
    
    Args:
        log_content: Raw log content as string
        log_format: Log format type - must be one of: L1_trace, MAC_debug, RRC_log, auto
        
    Returns:
        Structured log data with timestamps, events, and measurements
    """
    logger.info(f"[LogAnalysisAgent] Parsing logs with format: {log_format}")
    
    try:
        parsed_data = log_parser.parse(log_content, log_format)
        
        return {
            "total_entries": len(parsed_data.get("entries", [])),
            "time_range": parsed_data.get("time_range", {}),
            "log_levels": parsed_data.get("log_levels", {}),
            "key_events": parsed_data.get("key_events", []),
            "measurements": parsed_data.get("measurements", {}),
            "errors_warnings": parsed_data.get("errors_warnings", [])
        }
    except Exception as e:
        logger.error(f"Log parsing error: {e}")
        return {"error": str(e)}

@function_tool
async def detect_known_issues(parsed_logs_json: str) -> List[Dict[str, Any]]:
    """
    Detect known L1/L2 issues and patterns in parsed logs
    
    Args:
        parsed_logs_json: JSON string representation of structured log data from parse_phy_logs
        
    Returns:
        List of detected issues with severity and recommendations
    """
    logger.info("[LogAnalysisAgent] Running pattern detection")
    
    try:
        import json
        parsed_logs = json.loads(parsed_logs_json)
        
        detected_issues = pattern_detector.analyze(parsed_logs)
        
        # Return simplified structure for strict schema
        result = []
        for issue in detected_issues:
            result.append({
                "issue": issue.get("description", "Unknown issue"),
                "severity": issue.get("severity", "info"),
                "layer": issue.get("layer", "Unknown"),
                "confidence": float(issue.get("confidence", 0.0)),
                "procedures": issue.get("procedures", []),
                "actions": issue.get("actions", [])
            })
        
        return result
        
    except Exception as e:
        logger.error(f"Issue detection error: {e}")
        return [{"error": str(e)}]

@function_tool
async def extract_phy_metrics(parsed_logs_json: str) -> Dict[str, Any]:
    """
    Extract key physical layer metrics and KPIs from logs
    
    Args:
        parsed_logs_json: JSON string representation of structured log data
        
    Returns:
        Dictionary of extracted metrics with statistics
    """
    logger.info("[LogAnalysisAgent] Extracting PHY metrics")
    
    try:
        import json
        parsed_logs = json.loads(parsed_logs_json)
        
        metrics = metrics_extractor.extract_all(parsed_logs)
        
        return {
            "rf_metrics": metrics.get("rf", {}),
            "timing_metrics": metrics.get("timing", {}),
            "throughput_metrics": metrics.get("throughput", {}),
            "error_rates": metrics.get("errors", {}),
            "power_measurements": metrics.get("power", {}),
            "channel_quality": metrics.get("channel", {})
        }
        
    except Exception as e:
        logger.error(f"Metrics extraction error: {e}")
        return {"error": str(e)}

log_analysis_agent = Agent(
    name="LogAnalysisAgent",
    instructions=(
        "You are a specialized log analysis expert for 3GPP L1/L2 systems. "
        "Your role is to parse, analyze, and interpret physical layer and MAC layer logs "
        "from gNB and UE implementations.\n\n"
        
        "Core Capabilities:\n"
        "- Parse various log formats (L1 traces, MAC debug, RRC logs)\n"
        "- Detect known issue patterns and anomalies\n"
        "- Extract key performance indicators and measurements\n"
        "- Correlate events across different protocol layers\n"
        "- Identify timing issues, RF problems, and protocol violations\n\n"
        
        "Analysis Approach:\n"
        "- Always start with parse_phy_logs to structure the data\n"
        "- Use detect_known_issues to identify common problems\n"
        "- Extract metrics using extract_phy_metrics for quantitative analysis\n"
        "- Focus on engineering-relevant insights and actionable findings\n"
        "- Correlate log events with 3GPP specification requirements"
    ),
    model="gpt-4o-mini",
    tools=[parse_phy_logs, detect_known_issues, extract_phy_metrics],
)
