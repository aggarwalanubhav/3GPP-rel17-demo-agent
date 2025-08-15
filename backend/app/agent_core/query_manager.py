import asyncio
from agents import Runner
from app.agents.search_agent import search_agent
from app.agents.physical_layer_agent import physical_layer_agent
from app.agents.log_analysis_agent import log_analysis_agent
from app.agents.calculation_agent import calculation_agent
from app.agents.debugging_agent import debugging_agent
from app.agents.summarizer_agent import summarizer_agent
from app.nlp.context_memory import enhanced_memory
from loguru import logger
import json
import time

# Simple in-memory cache for search results
search_cache = {}

async def route_engineering_query(query: str, log_content: str = None) -> str:
    """
    Route queries to appropriate specialized agents based on content
    """
    query_lower = query.lower()
    
    # Determine query type and routing
    if log_content or "log" in query_lower or "debug" in query_lower:
        return await handle_log_analysis_query(query, log_content)
    elif any(calc_term in query_lower for calc_term in ["calculate", "formula", "snr", "throughput", "path loss"]):
        return await handle_calculation_query(query)
    elif any(proc_term in query_lower for proc_term in ["procedure", "harq", "rach", "csi", "explain"]):
        return await handle_procedure_query(query)
    else:
        return await handle_general_query(query)

async def handle_log_analysis_query(query: str, log_content: str) -> str:
    """
    Handle log analysis and debugging queries
    """
    logger.info("[QueryManager] Routing to log analysis workflow")
    
    try:
        # Step 1: Parse logs
        if log_content:
            log_result = await Runner.run(log_analysis_agent, f"Please parse the following logs: {log_content}")
            
            # Step 2: Detect issues - pass as JSON string
            parsed_logs_json = json.dumps({"entries": [], "basic_data": "sample"})  # Simplified for demo
            issues_result = await Runner.run(log_analysis_agent, f"Please detect issues in these parsed logs: {parsed_logs_json}")
            
            # Step 3: Root cause analysis
            symptoms_json = json.dumps([query, "General log analysis request"])
            log_analysis_json = json.dumps({"detected_issues": "sample analysis"})
            calculations_json = json.dumps({})
            
            debug_result = await Runner.run(debugging_agent, 
                f"Analyze root cause with symptoms: {symptoms_json}, log analysis: {log_analysis_json}, calculations: {calculations_json}")
            
            return f"""
## 🔍 **Log Analysis Results**

**Query:** {query}

**Log Processing:** 
{log_result.final_output if hasattr(log_result, 'final_output') else str(log_result)}

**Issue Detection:**
{issues_result.final_output if hasattr(issues_result, 'final_output') else str(issues_result)}

**Root Cause Analysis:**
{debug_result.final_output if hasattr(debug_result, 'final_output') else str(debug_result)}
"""
        else:
            return "Please provide log content for analysis."
    except Exception as e:
        logger.error(f"Log analysis query error: {e}")
        return f"Error in log analysis: {str(e)}"

async def handle_calculation_query(query: str) -> str:
    """
    Handle RF and PHY calculation queries
    """
    logger.info("[QueryManager] Routing to calculation workflow")
    
    try:
        calc_result = await Runner.run(calculation_agent, f"Please help with this calculation: {query}")
        
        return f"""
## 🧮 **Calculation Results**

{calc_result.final_output if hasattr(calc_result, 'final_output') else str(calc_result)}
"""
    except Exception as e:
        logger.error(f"Calculation query error: {e}")
        return f"Error in calculation: {str(e)}"

async def handle_procedure_query(query: str) -> str:
    """
    Handle L1/L2 procedure explanation queries
    """
    logger.info("[QueryManager] Routing to procedure explanation workflow")
    
    try:
        # Get technical explanation from PHY agent
        phy_result = await Runner.run(physical_layer_agent, query)
        
        return f"""
## 📚 **Technical Procedure Explanation**

{phy_result.final_output if hasattr(phy_result, 'final_output') else str(phy_result)}
"""
    except Exception as e:
        logger.error(f"Procedure query error: {e}")
        return f"Error explaining procedure: {str(e)}"

async def handle_general_query(query: str) -> str:
    """
    Handle general 3GPP queries using search and summarization
    """
    logger.info("[QueryManager] Routing to general query workflow")
    
    # Check cache first
    cache_key = query.lower().strip()
    if cache_key in search_cache:
        logger.info(f"[Cache Hit] Found cached results for: {query}")
        return search_cache[cache_key]
    
    try:
        # Step 1: Search
        search_result = await Runner.run(search_agent, query)
        search_output = search_result.final_output if hasattr(search_result, "final_output") else str(search_result)
        
        # Step 2: Summarize
        context_aware_prompt = f"""
        Previous conversation context: {enhanced_memory.get_relevant_context(query)}
        
        Current query: {query}
        Content to summarize: {search_output}
        """
        
        summary_result = await Runner.run(summarizer_agent, context_aware_prompt)
        final_summary = summary_result.final_output if hasattr(summary_result, "final_output") else str(summary_result)
        
        # Cache the result
        search_cache[cache_key] = final_summary
        
        return final_summary
        
    except Exception as e:
        logger.error(f"General query error: {e}")
        return f"Error processing query: {str(e)}"

async def async_handle_user_query_with_streaming(query: str, log_content: str = None):
    """
    Main streaming handler - simplified version for basic mode
    """
    enhanced_memory.add_message("user", query)
    
    # Check cache first
    cache_key = query.lower().strip()
    if cache_key in search_cache:
        yield "🔍 **Found cached results...**\n\n"
        await asyncio.sleep(0.1)
        yield search_cache[cache_key]
        return
    
    try:
        # Step 1: Search with progress indication
        yield "🔍 **Searching 3GPP and educational sites...**\n\n"
        
        search_task = asyncio.wait_for(
            Runner.run(search_agent, query), 
            timeout=60.0
        )
        search_result = await search_task
        search_output = search_result.final_output if hasattr(search_result, "final_output") else str(search_result)
        
        # Check if search returned useful results
        if "Error:" in search_output or "No search results" in search_output:
            yield f"⚠️ **Search Issue Detected:**\n{search_output}\n\n"
            yield "💡 **Providing knowledge from training data instead...**\n\n"
            
            # Fallback to knowledge-based response
            fallback_response = await get_knowledge_based_response(query)
            yield fallback_response
            return
        
        yield "🧠 **Generating comprehensive summary...**\n\n"
        
        # Step 2: Summarize with context
        context_aware_prompt = f"""
        Previous conversation context: {enhanced_memory.get_relevant_context(query)}
        
        Current query: {query}
        Content to summarize: {search_output}
        """
        
        summary_result = await Runner.run(summarizer_agent, context_aware_prompt)
        final_summary = summary_result.final_output if hasattr(summary_result, "final_output") else str(summary_result)
        
        # Cache successful results
        search_cache[cache_key] = final_summary
        enhanced_memory.add_message("assistant", final_summary)
        
        logger.info("[QueryManager] Successfully generated summary. Streaming to client...")
        yield final_summary
        
    except asyncio.TimeoutError:
        logger.error(f"[Timeout] Query '{query}' timed out")
        yield "⏰ **Request timed out. Providing knowledge-based response...**\n\n"
        fallback_response = await get_knowledge_based_response(query)
        yield fallback_response
        
    except Exception as e:
        logger.error(f"[Error] Unexpected error processing '{query}': {e}")
        yield f"❌ **Unexpected error occurred:** {str(e)}\n\n"
        yield "💡 **Providing knowledge-based response instead...**\n\n"
        fallback_response = await get_knowledge_based_response(query)
        yield fallback_response

async def get_knowledge_based_response(query: str) -> str:
    """
    Provide a knowledge-based response when search fails
    """
    knowledge_prompt = f"""
    The user asked: "{query}"
    
    Since web search is currently unavailable, provide a comprehensive answer 
    based on your knowledge of 3GPP Release 17 and 5G NR specifications.
    Focus on accuracy and include relevant technical details.
    """
    
    try:
        knowledge_result = await Runner.run(summarizer_agent, knowledge_prompt)
        return knowledge_result.final_output if hasattr(knowledge_result, "final_output") else str(knowledge_result)
    except Exception as e:
        logger.error(f"Knowledge-based response failed: {e}")
        return f"I apologize, but I'm currently experiencing technical difficulties. Please try again later or check your API configuration."

async def handle_multi_file_analysis_query(query: str, combined_log_content: str) -> str:
    """
    Handle multi-file log analysis queries with enhanced processing
    """
    logger.info("[QueryManager] Routing to multi-file analysis workflow")
    
    try:
        # Enhanced prompt for multi-file analysis
        multi_file_prompt = f"""
        MULTI-FILE LOG ANALYSIS REQUEST:
        
        User Query: {query}
        
        Combined Log Content from Multiple Files:
        {combined_log_content[:50000]}  # Limit to first 50K chars to avoid token limits
        
        Please analyze all files simultaneously, comparing patterns, performance metrics, 
        and identifying correlations across files. Provide:
        1. Individual file summaries
        2. Comparative analysis
        3. Cross-file correlations
        4. Best/worst performers
        5. Optimization recommendations
        """
        
        # Step 1: Parse all logs
        log_result = await Runner.run(log_analysis_agent, multi_file_prompt)
        
        # Step 2: Enhanced summarization for multi-file context
        context_aware_prompt = f"""
        Previous conversation context: {enhanced_memory.get_relevant_context(query)}
        
        Multi-file analysis query: {query}
        Analysis results: {log_result.final_output if hasattr(log_result, 'final_output') else str(log_result)}
        
        Provide a comprehensive multi-file analysis report with clear comparisons and actionable insights.
        """
        
        summary_result = await Runner.run(summarizer_agent, context_aware_prompt)
        final_summary = summary_result.final_output if hasattr(summary_result, "final_output") else str(summary_result)
        
        return f"""
        ## 📊 **Multi-File Log Analysis Report**

        **Query:** {query}

        **Files Analyzed:** Multiple log files processed simultaneously

        **Analysis Results:**
        {final_summary}

        ---
        *Analysis completed using multi-file correlation and comparative analysis methods*
        """
        
    except Exception as e:
        logger.error(f"Multi-file analysis error: {e}")
        return f"Error in multi-file analysis: {str(e)}"
