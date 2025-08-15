import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
SEARCH_API_KEY = os.getenv("SEARCH_API_KEY")
SEARCH_ENGINE_ID = os.getenv("SEARCH_ENGINE_ID")

# Model Configuration
MODEL_NAME = "gpt-4o-mini"
SEARCH_TIMEOUT = 8  # seconds
MAX_HISTORY = 15
CACHE_TTL = 3600  # 1 hour

# Performance Optimization
ENABLE_PARALLEL_PROCESSING = True
ENABLE_RESULT_CACHING = True
ENABLE_CONTEXT_LEARNING = True

# Engineering-specific Settings
ENGINEERING_MODE_ENABLED = True
MAX_LOG_SIZE_MB = 50  # Maximum log file size for processing
VECTOR_DB_PATH = "./knowledge/vector_db"
SPECS_DIRECTORY = "./knowledge/specs"

# L1/L2 Analysis Configuration
L1_LOG_PATTERNS = {
    "timestamp_format": "%Y-%m-%d %H:%M:%S.%f",
    "max_entries_per_analysis": 10000,
    "critical_procedures": ["RACH", "HARQ", "CSI", "Power Control"]
}

L2_ANALYSIS_CONFIG = {
    "supported_layers": ["MAC", "RLC", "PDCP"],
    "max_bearer_analysis": 32,
    "qos_thresholds": {
        "latency_ms": 10,
        "throughput_mbps": 100,
        "packet_loss_rate": 0.001
    }
}

# Calculation Library Settings
CALCULATION_PRECISION = 4  # Decimal places for calculations
RF_FREQUENCY_BANDS = {
    "n1": 2100,   # MHz
    "n3": 1800,
    "n7": 2600,
    "n78": 3500,
    "n79": 4700
}

# Debug and Logging
DEBUG_MODE = os.getenv("DEBUG_MODE", "False").lower() == "true"
LOG_LEVEL = "DEBUG" if DEBUG_MODE else "INFO"
ENABLE_PERFORMANCE_LOGGING = True
