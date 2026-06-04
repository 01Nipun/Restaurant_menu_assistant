"""
GCP Vertex AI Configuration
Update PROJECT_ID and LOCATION with your GCP details.
"""

import os

# ===== RESTAURANT SETTINGS =====
RESTAURANT_NAME = "The Royal Kitchen"          # Change this to any restaurant name
RESTAURANT_TAGLINE = "Authentic Multi-Cuisine Dining"
RESTAURANT_EMOJI = "👑"


# ===== GCP SETTINGS =====
# Replace with your actual GCP Project ID
PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "")
LOCATION = os.environ.get("GCP_LOCATION", " ")

# ===== MODEL SETTINGS =====
LLM_MODEL = "gemini-2.5-flash"

# Vertex AI Embedding Model (NO HuggingFace needed!)
EMBEDDING_MODEL = "text-embedding-004"

# ===== RETRIEVER SETTINGS =====
TOP_K = 10
SIMILARITY_THRESHOLD = 0.45

# ===== ACCURACY SETTINGS =====
HIGH_CONFIDENCE_THRESHOLD = 85
MEDIUM_CONFIDENCE_THRESHOLD = 70
MAX_RETRIES = 2

# ===== PATHS =====
MENU_DATA_PATH = "data/menu_data.json"
CHROMA_DB_PATH = "data/chroma_db"
SQLITE_DB_PATH = "data/accuracy_log.db"
CHROMA_COLLECTION = "restaurant_menu"
ORDER_DB_PATH = "data/orders.db"   

# ===== ACCURACY WEIGHTS =====
WEIGHT_FAITHFULNESS = 0.40
WEIGHT_RELEVANCE = 0.30
WEIGHT_COVERAGE = 0.15
WEIGHT_VALIDATION = 0.15


# ===== ORDER SETTINGS =====                # 🆕 NEW
LOYALTY_DISCOUNT_THRESHOLD = 3   # Orders needed for loyalty discount
LOYALTY_DISCOUNT_PERCENT = 10    # 10% discount for loyal customers



