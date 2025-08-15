from agents import Agent, function_tool
from typing import Dict, List, Any
from loguru import logger

@function_tool
async def analyze_root_cause(symptoms_json: str, log_analysis_json: str, calculations_json: str) -> Dict[str, Any]:
    """
    Perform root cause analysis combining symptoms, logs, and calculations
    
    Args:
        symptoms_json: JSON array of observed issues/symptoms
        log_analysis_json: JSON string with results from log analysis agent
        calculations_json: JSON string with results from calculation agent
        
    Returns:
        Root cause analysis with debugging recommendations
    """
    logger.info("[DebuggingAgent] Performing root cause analysis")
    
    try:
        import json
        symptoms = json.loads(symptoms_json)
        log_analysis = json.loads(log_analysis_json) if log_analysis_json else {}
        calculations = json.loads(calculations_json) if calculations_json else {}
        
        # Analyze patterns and correlations
        analysis_results = {
            "primary_suspects": [],
            "secondary_factors": [],
            "debugging_steps": [],
            "measurement_points": [],
            "validation_tests": []
        }
        
        # Layer-specific analysis
        for symptom in symptoms:
            symptom_upper = str(symptom).upper()
            if any(term in symptom_upper for term in ["RF", "RSRP", "SIGNAL"]):
                analysis_results["primary_suspects"].append({
                    "category": "RF/Propagation",
                    "likelihood": "High",
                    "description": "RF propagation or antenna issues",
                    "debugging_focus": ["antenna alignment", "cable losses", "interference"]
                })
            
            elif any(term in symptom_upper for term in ["HARQ", "RETRANSMISSION", "NACK"]):
                analysis_results["primary_suspects"].append({
                    "category": "L1/MAC",
                    "likelihood": "High", 
                    "description": "HARQ or MAC scheduling issues",
                    "debugging_focus": ["timing alignment", "power control", "scheduling conflicts"]
                })
        
        return analysis_results
        
    except Exception as e:
        logger.error(f"Root cause analysis error: {e}")
        return {"error": str(e)}

@function_tool
async def generate_debugging_plan(root_cause_analysis_json: str, engineer_level: str = "L2") -> Dict[str, Any]:
    """
    Generate step-by-step debugging plan for L1/L2 engineers
    
    Args:
        root_cause_analysis_json: JSON string with output from analyze_root_cause
        engineer_level: Experience level - must be one of: L1, L2, L3
        
    Returns:
        Structured debugging plan with priorities and methods
    """
    logger.info(f"[DebuggingAgent] Generating debugging plan for {engineer_level} engineer")
    
    try:
        import json
        root_cause_analysis = json.loads(root_cause_analysis_json)
        
        debugging_plan = {
            "immediate_actions": [],
            "investigation_steps": [],
            "measurement_plan": [],
            "tools_required": [],
            "escalation_criteria": []
        }
        
        # Customize based on engineer level
        if engineer_level == "L1":
            debugging_plan["immediate_actions"] = [
                "Collect additional logs with increased verbosity",
                "Document exact error reproduction steps",
                "Gather environmental and configuration details"
            ]
        else:
            debugging_plan["immediate_actions"] = [
                "Analyze timing relationships in logs",
                "Validate RF measurements against link budget",
                "Check protocol state machines and transitions"
            ]
        
        return debugging_plan
        
    except Exception as e:
        logger.error(f"Debugging plan generation error: {e}")
        return {"error": str(e)}

debugging_agent = Agent(
    name="DebuggingAgent",
    instructions=(
        "You are an expert debugging specialist for 3GPP L1/L2 systems. "
        "Your role is to synthesize information from logs, calculations, and symptoms "
        "to provide systematic root cause analysis and debugging guidance.\n\n"
        
        "Root Cause Analysis Expertise:\n"
        "- Correlate symptoms across multiple protocol layers\n"
        "- Identify timing, RF, and protocol-related issues\n"
        "- Consider system-level interactions and dependencies\n"
        "- Distinguish between implementation bugs and configuration issues\n\n"
        
        "Debugging Methodology:\n"
        "- Start with most likely causes based on symptom patterns\n"
        "- Provide systematic investigation steps\n"
        "- Suggest specific measurement points and validation tests\n"
        "- Include escalation criteria for complex issues\n"
        "- Adapt recommendations based on engineer experience level\n\n"
        
        "Engineering Focus:\n"
        "- Provide actionable debugging steps\n"
        "- Include tool recommendations and configuration suggestions\n"
        "- Consider field deployment constraints\n"
        "- Reference 3GPP specifications for validation criteria"
    ),
    model="gpt-4o-mini",
    tools=[analyze_root_cause, generate_debugging_plan],
)
