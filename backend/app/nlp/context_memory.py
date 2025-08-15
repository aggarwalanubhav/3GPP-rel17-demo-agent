import json
import hashlib
from datetime import datetime
from collections import defaultdict, deque
from config.settings import MAX_HISTORY
from loguru import logger
import pickle
import os

class EnhancedContextMemory:
    def __init__(self, persist_file: str = "session_memory.pkl"):
        self.history = []
        self.persist_file = persist_file
        self.session_data = {
            "user_preferences": {},
            "query_patterns": defaultdict(int),
            "topic_interests": defaultdict(int),
            "common_followups": defaultdict(list),
            "engineering_focus_areas": defaultdict(int),
            "problem_categories": defaultdict(int)
        }
        self.knowledge_graph = defaultdict(list)
        self.technical_context = {
            "current_analysis_mode": "general",  # general, log_analysis, calculation, debugging
            "active_procedures": [],
            "current_layer_focus": ["L1", "L2"],
            "recent_calculations": deque(maxlen=10),
            "debugging_session": None
        }
        self.load_session_data()
        
    def add_message(self, role: str, content: str):
        timestamp = datetime.now().isoformat()
        message_entry = {
            "role": role, 
            "content": content, 
            "timestamp": timestamp,
            "session_context": self.get_current_session_context()
        }
        
        self.history.append(message_entry)
        
        # Maintain sliding window
        if len(self.history) > MAX_HISTORY * 2:
            self.history = self.history[-MAX_HISTORY:]
        
        # Auto-save periodically
        if len(self.history) % 10 == 0:
            self.save_session_data()
            
    def learn_from_interaction(self, query: str, response: str):
        """
        Enhanced learning from user interactions with engineering focus
        """
        # Extract key topics from query
        topics = self.extract_topics(query)
        for topic in topics:
            self.session_data["topic_interests"][topic] += 1
            
        # Detect engineering focus areas
        engineering_areas = self.extract_engineering_areas(query)
        for area in engineering_areas:
            self.session_data["engineering_focus_areas"][area] += 1
        
        # Detect problem categories
        problem_categories = self.extract_problem_categories(query, response)
        for category in problem_categories:
            self.session_data["problem_categories"][category] += 1
            
        # Store query pattern with enhanced metadata
        query_hash = hashlib.md5(query.lower().encode()).hexdigest()[:8]
        self.session_data["query_patterns"][query_hash] = {
            "original_query": query,
            "response_summary": response[:200] + "..." if len(response) > 200 else response,
            "topics": topics,
            "engineering_areas": engineering_areas,
            "problem_categories": problem_categories,
            "timestamp": datetime.now().isoformat(),
            "context_mode": self.technical_context["current_analysis_mode"]
        }
        
        # Update technical context
        self.update_technical_context(query, response)
        
        logger.info(f"[Learning] Enhanced learning for topics: {topics}, areas: {engineering_areas}")
    
    def extract_topics(self, text: str) -> list:
        """
        Enhanced topic extraction for 3GPP Rel17 and engineering terms
        """
        topics = []
        text_lower = text.lower()
        
        # L1 Physical Layer topics
        l1_keywords = [
            "rach", "harq", "csi", "cqi", "pmi", "ri", "srs",
            "pucch", "pusch", "pdcch", "pdsch", "prach",
            "channel estimation", "beamforming", "mimo",
            "timing advance", "power control", "scheduling"
        ]
        
        # L2 Data Link Layer topics  
        l2_keywords = [
            "mac", "rlc", "pdcp", "rlf", "carrier aggregation",
            "dual connectivity", "scg", "mcg", "bearer",
            "qos", "drb", "srb"
        ]
        
        # RF and measurements
        rf_keywords = [
            "rsrp", "rsrq", "sinr", "rssi", "bler", "fer",
            "throughput", "latency", "path loss", "interference"
        ]
        
        # 3GPP Rel17 specific features
        rel17_keywords = [
            "sidelink", "nr", "5g", "ue", "gnb", "network slicing",
            "positioning", "iab", "redcap", "urllc", "embb", "mmtc"
        ]
        
        all_keywords = l1_keywords + l2_keywords + rf_keywords + rel17_keywords
        
        for keyword in all_keywords:
            if keyword in text_lower:
                topics.append(keyword)
                
        return list(set(topics))  # Remove duplicates
    
    def extract_engineering_areas(self, text: str) -> list:
        """
        Extract specific engineering focus areas
        """
        areas = []
        text_lower = text.lower()
        
        area_keywords = {
            "rf_optimization": ["rf", "antenna", "propagation", "coverage", "interference"],
            "performance_analysis": ["throughput", "latency", "kpi", "performance", "optimization"],
            "protocol_debugging": ["debug", "trace", "log", "error", "failure", "issue"],
            "measurement_validation": ["measurement", "validate", "verify", "test", "check"],
            "capacity_planning": ["capacity", "load", "scaling", "dimensioning"],
            "field_troubleshooting": ["field", "site", "troubleshoot", "problem", "issue"]
        }
        
        for area, keywords in area_keywords.items():
            if any(keyword in text_lower for keyword in keywords):
                areas.append(area)
                
        return areas
    
    def extract_problem_categories(self, query: str, response: str) -> list:
        """
        Extract problem categories from query and response analysis
        """
        categories = []
        combined_text = (query + " " + response).lower()
        
        category_indicators = {
            "timing_issues": ["timing", "synchronization", "delay", "latency"],
            "rf_problems": ["rf", "signal", "coverage", "interference", "path loss"],
            "protocol_errors": ["protocol", "procedure", "state", "violation"],
            "performance_degradation": ["slow", "poor", "degraded", "low throughput"],
            "configuration_issues": ["config", "parameter", "setting", "mismatch"],
            "hardware_problems": ["hardware", "equipment", "device", "failure"]
        }
        
        for category, indicators in category_indicators.items():
            if any(indicator in combined_text for indicator in indicators):
                categories.append(category)
                
        return categories
    
    def update_technical_context(self, query: str, response: str):
        """
        Update technical context based on current interaction
        """
        query_lower = query.lower()
        
        # Determine analysis mode
        if "log" in query_lower or "debug" in query_lower:
            self.technical_context["current_analysis_mode"] = "log_analysis"
        elif "calculate" in query_lower or "formula" in query_lower:
            self.technical_context["current_analysis_mode"] = "calculation"
        elif "procedure" in query_lower or "explain" in query_lower:
            self.technical_context["current_analysis_mode"] = "general"
        
        # Track active procedures
        procedures = ["rach", "harq", "csi", "handover", "paging"]
        for proc in procedures:
            if proc in query_lower and proc not in self.technical_context["active_procedures"]:
                self.technical_context["active_procedures"].append(proc)
        
        # Limit active procedures list
        if len(self.technical_context["active_procedures"]) > 5:
            self.technical_context["active_procedures"] = self.technical_context["active_procedures"][-5:]
    
    def get_relevant_context(self, current_query: str) -> str:
        """
        Enhanced context retrieval with engineering relevance
        """
        if len(self.history) < 2:
            return "No previous context."
        
        current_topics = set(self.extract_topics(current_query))
        current_areas = set(self.extract_engineering_areas(current_query))
        
        # Get semantically relevant previous interactions
        relevant_history = []
        for msg in self.history[-10:]:  # Last 10 messages
            if msg["role"] == "user":
                msg_topics = set(self.extract_topics(msg["content"]))
                msg_areas = set(self.extract_engineering_areas(msg["content"]))
                
                # Calculate relevance score
                topic_overlap = len(current_topics.intersection(msg_topics))
                area_overlap = len(current_areas.intersection(msg_areas))
                relevance_score = topic_overlap + area_overlap
                
                if relevance_score > 0:
                    relevant_history.append((relevance_score, msg))
        
        # Sort by relevance and build context
        relevant_history.sort(key=lambda x: x[0], reverse=True)
        
        context_parts = []
        context_parts.append(f"**Current Analysis Mode:** {self.technical_context['current_analysis_mode']}")
        context_parts.append(f"**Active Procedures:** {', '.join(self.technical_context['active_procedures'])}")
        
        if relevant_history:
            context_parts.append("**Relevant Previous Context:**")
            for score, msg in relevant_history[:3]:  # Top 3 relevant messages
                context_parts.append(f"- Previous Q: {msg['content'][:100]}...")
        
        return "\n".join(context_parts)
    
    def get_current_session_context(self) -> dict:
        """
        Get current session context snapshot
        """
        return {
            "analysis_mode": self.technical_context["current_analysis_mode"],
            "active_procedures": self.technical_context["active_procedures"].copy(),
            "layer_focus": self.technical_context["current_layer_focus"].copy(),
            "top_interests": dict(sorted(
                self.session_data["topic_interests"].items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:5])
        }
    
    def get_personalized_suggestions(self) -> list:
        """
        Generate enhanced personalized suggestions for engineering queries
        """
        suggestions = []
        
        # Based on topic interests
        top_topics = sorted(
            self.session_data["topic_interests"].items(), 
            key=lambda x: x[1], 
            reverse=True
        )[:3]
        
        for topic, _ in top_topics:
            suggestions.append(f"Explain {topic} procedure in detail")
            suggestions.append(f"Debug {topic} issues in logs")
        
        # Based on engineering focus areas
        top_areas = sorted(
            self.session_data["engineering_focus_areas"].items(),
            key=lambda x: x[1],
            reverse=True
        )[:2]
        
        for area, _ in top_areas:
            if area == "rf_optimization":
                suggestions.append("Calculate path loss and link budget")
            elif area == "performance_analysis":
                suggestions.append("Analyze throughput and latency metrics")
        
        # Based on current analysis mode
        mode = self.technical_context["current_analysis_mode"]
        if mode == "log_analysis":
            suggestions.extend([
                "Detect patterns in current logs",
                "Extract performance metrics from logs"
            ])
        elif mode == "calculation":
            suggestions.extend([
                "Validate RF measurements against specs",
                "Calculate channel capacity and throughput"
            ])
        
        return suggestions[:8]  # Return top 8 suggestions
    
    def save_session_data(self):
        """
        Save session data to persistent storage
        """
        try:
            data_to_save = {
                "session_data": dict(self.session_data),
                "technical_context": {
                    k: list(v) if isinstance(v, deque) else v 
                    for k, v in self.technical_context.items()
                },
                "knowledge_graph": dict(self.knowledge_graph),
                "save_timestamp": datetime.now().isoformat()
            }
            
            with open(self.persist_file, 'wb') as f:
                pickle.dump(data_to_save, f)
                
            logger.info(f"[Memory] Session data saved to {self.persist_file}")
            
        except Exception as e:
            logger.error(f"[Memory] Failed to save session data: {e}")
    
    def load_session_data(self):
        """
        Load session data from persistent storage
        """
        try:
            if os.path.exists(self.persist_file):
                with open(self.persist_file, 'rb') as f:
                    saved_data = pickle.load(f)
                
                # Restore data with safe defaults
                self.session_data.update(saved_data.get("session_data", {}))
                
                saved_context = saved_data.get("technical_context", {})
                for key, value in saved_context.items():
                    if key == "recent_calculations":
                        self.technical_context[key] = deque(value, maxlen=10)
                    else:
                        self.technical_context[key] = value
                
                self.knowledge_graph.update(saved_data.get("knowledge_graph", {}))
                
                logger.info(f"[Memory] Session data loaded from {self.persist_file}")
        
        except Exception as e:
            logger.error(f"[Memory] Failed to load session data: {e}")
    
    def export_session_data(self) -> dict:
        """
        Export comprehensive session data for analysis or backup
        """
        return {
            "history": self.history,
            "session_data": dict(self.session_data),
            "technical_context": {
                k: list(v) if isinstance(v, deque) else v 
                for k, v in self.technical_context.items()
            },
            "knowledge_graph": dict(self.knowledge_graph),
            "export_timestamp": datetime.now().isoformat(),
            "session_stats": {
                "total_interactions": len(self.history),
                "top_topics": dict(sorted(
                    self.session_data["topic_interests"].items(), 
                    key=lambda x: x[1], 
                    reverse=True
                )[:10]),
                "engineering_focus": dict(sorted(
                    self.session_data["engineering_focus_areas"].items(),
                    key=lambda x: x[1],
                    reverse=True
                )[:5])
            }
        }
    
    def clear_session(self):
        """
        Clear current session data while preserving learned patterns
        """
        self.history.clear()
        self.technical_context = {
            "current_analysis_mode": "general",
            "active_procedures": [],
            "current_layer_focus": ["L1", "L2"],
            "recent_calculations": deque(maxlen=10),
            "debugging_session": None
        }
        logger.info("[Memory] Session cleared, learned patterns preserved")

# Create global enhanced memory instance
enhanced_memory = EnhancedContextMemory()
