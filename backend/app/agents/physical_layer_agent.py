import os
from agents import Agent, function_tool
from app.knowledge.embeddings_manager import SpecEmbeddingsManager
from app.knowledge.calculations_library import PHYCalculations
from typing import List, Dict, Any
from loguru import logger

spec_manager = SpecEmbeddingsManager()
phy_calc = PHYCalculations()

@function_tool
async def search_3gpp_specifications(query: str, layers_json: str = '["L1", "L2"]') -> str:
    """
    Search locally stored 3GPP specifications for L1/L2 technical details
    
    Args:
        query: Technical query about physical layer procedures
        layers_json: JSON array of protocol layers to focus on, e.g., ["L1", "L2"]
        
    Returns:
        Relevant specification excerpts with section references
    """
    logger.info(f"[PhysicalLayerAgent] Searching specs for: {query}")
    
    try:
        import json
        layers = json.loads(layers_json)
        
        # Search in local 3GPP specification embeddings
        results = spec_manager.semantic_search(
            query=query,
            layers=layers,
            top_k=5,
            relevance_threshold=0.75
        )
        
        if not results:
            return f"No relevant specifications found for '{query}' in {layers} layers"
        
        formatted_results = []
        for result in results:
            formatted_results.append(
                f"📋 **{result['spec_number']} - {result['section']}**\n"
                f"{result['content'][:500]}...\n"
                f"*Reference: {result['reference']}*\n"
            )
        
        return "\n".join(formatted_results)
        
    except Exception as e:
        logger.error(f"Specification search error: {e}")
        return f"Error searching specifications: {str(e)}"

@function_tool
async def explain_phy_procedure(procedure_name: str, context: str = "") -> str:
    """
    Explain physical layer procedures with technical depth
    
    Args:
        procedure_name: Name of the PHY procedure (e.g., RACH, HARQ, CSI)
        context: Additional context about the specific scenario
        
    Returns:
        Detailed technical explanation with references
    """
    logger.info(f"[PhysicalLayerAgent] Explaining procedure: {procedure_name}")
    
    try:
        # Get procedure details from specifications
        spec_query = f"{procedure_name} procedure physical layer {context}"
        spec_details = await search_3gpp_specifications(spec_query, '["L1", "L2"]')
        
        return f"""
## 🔧 **{procedure_name} Physical Layer Procedure**

**Context:** {context if context else 'General implementation'}

**Technical Details from 3GPP Specifications:**
{spec_details}

**Key Engineering Considerations:**
- Implementation complexity and timing requirements
- Interaction with other L1/L2 procedures
- Common failure modes and debugging approaches
"""
        
    except Exception as e:
        logger.error(f"Procedure explanation error: {e}")
        return f"Error explaining {procedure_name}: {str(e)}"

physical_layer_agent = Agent(
    name="PhysicalLayerAgent",
    instructions=(
        "You are an expert 3GPP Physical Layer (L1) and Data Link Layer (L2) engineer "
        "with deep knowledge of gNB and UE implementations. Your expertise covers:\n\n"
        
        "L1 Physical Layer:\n"
        "- RF procedures: RACH, PUCCH, PUSCH, PDCCH, PDSCH\n"
        "- Channel estimation, beamforming, MIMO\n"
        "- Timing advance, power control, scheduling\n"
        "- Modulation, coding, HARQ procedures\n"
        "- CSI reporting, SRS transmission\n\n"
        
        "L2 Data Link Layer:\n"
        "- MAC procedures and scheduling\n"
        "- RLC acknowledged/unacknowledged modes\n"
        "- PDCP security and compression\n"
        "- Carrier aggregation, dual connectivity\n\n"
        
        "Engineering Focus:\n"
        "- Always reference official 3GPP specifications using search_3gpp_specifications\n"
        "- Provide mathematical formulations when relevant\n"
        "- Consider real-world implementation constraints\n"
        "- Focus on debugging and troubleshooting approaches\n"
        "- Suggest measurement points and validation methods\n\n"
        
        "Use explain_phy_procedure for detailed procedure explanations."
    ),
    model="gpt-4o-mini",
    tools=[search_3gpp_specifications, explain_phy_procedure],
)
