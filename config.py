"""
Configuration settings for AutoStream AI Agent.
"""

import os
from pathlib import Path

# Project directories
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Logging configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Agent configuration
AGENT_NAME = "AutoStream"
AGENT_VERSION = "0.1.0"

# RAG configuration (placeholder)
RAG_ENABLED = True
RAG_CHUNK_SIZE = 512
RAG_OVERLAP = 50

# Intent detection configuration (placeholder)
INTENT_CONFIDENCE_THRESHOLD = 0.7
