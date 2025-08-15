from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import sys
import os

# Add path to your existing modules
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

from app.agents.log_analysis_agent import log_analysis_agent
from app.agents.calculation_agent import calculation_agent
from app.agents.debugging_agent import debugging_agent
from agents import Runner

router = APIRouter()

class AnalysisRequest(BaseModel):
    content: str
    analysis_type: str  # "logs", "calculations", "debugging"
    parameters: Optional[Dict[str, Any]] = None

class AnalysisResponse(BaseModel):
    result: str
    analysis_type: str
    confidence: Optional[float] = None
    recommendations: Optional[List[str]] = None

@router.post("/logs", response_model=AnalysisResponse)
async def analyze_logs(request: AnalysisRequest):
    """
    Analyze log content for patterns and issues
    """
    try:
        result = await Runner.run(log_analysis_agent, request.content)
        
        return AnalysisResponse(
            result=result.final_output if hasattr(result, 'final_output') else str(result),
            analysis_type="logs",
            confidence=0.85,
            recommendations=["Check HARQ processes", "Validate RF measurements", "Review timing parameters"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Log analysis failed: {str(e)}")

@router.post("/calculations", response_model=AnalysisResponse)
async def perform_calculations(request: AnalysisRequest):
    """
    Perform RF and PHY calculations
    """
    try:
        result = await Runner.run(calculation_agent, request.content)
        
        return AnalysisResponse(
            result=result.final_output if hasattr(result, 'final_output') else str(result),
            analysis_type="calculations",
            confidence=0.95,
            recommendations=["Validate against 3GPP specs", "Consider environmental factors", "Check measurement accuracy"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Calculation failed: {str(e)}")

@router.post("/debug", response_model=AnalysisResponse)
async def debug_issues(request: AnalysisRequest):
    """
    Debug identified issues and provide recommendations
    """
    try:
        result = await Runner.run(debugging_agent, request.content)
        
        return AnalysisResponse(
            result=result.final_output if hasattr(result, 'final_output') else str(result),
            analysis_type="debugging",
            confidence=0.80,
            recommendations=["Follow systematic debugging approach", "Check configuration parameters", "Validate test environment"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Debugging failed: {str(e)}")

@router.get("/capabilities")
async def get_analysis_capabilities():
    """
    Get available analysis capabilities
    """
    return {
        "log_analysis": {
            "supported_formats": ["L1_trace", "MAC_debug", "RRC_log"],
            "detectable_issues": ["HARQ failures", "RACH failures", "Timing issues", "Power control anomalies"],
            "extractable_metrics": ["RSRP", "RSRQ", "SINR", "Throughput", "Error rates"]
        },
        "calculations": {
            "rf_calculations": ["Path loss", "SNR/SINR", "Link budget", "Coverage analysis"],
            "phy_calculations": ["Throughput estimation", "Timing advance", "Power control", "Channel capacity"],
            "validation": ["3GPP spec compliance", "Measurement validation", "Parameter optimization"]
        },
        "debugging": {
            "root_cause_analysis": True,
            "systematic_debugging": True,
            "recommendation_engine": True,
            "multi_layer_correlation": ["L1", "L2", "L3"]
        }
    }
