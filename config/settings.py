import os
from dotenv import load_dotenv

load_dotenv()
#API KEYS
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

#MODEL CONFIG
GEMINI_MODEL = "models/gemini-2.5-flash"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

#RAG CONFIG

TOP_K_RESULTS = 5
CONFIDENCE_THRESHOLD = 0.6
MAX_WEB_PAGES = 5
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

#CACHE
CACHE_DB_PATH = "cache.db"

#SEARCH
SEARCH_PROVIDER = "duckduckgo"

# Cache configuration
CACHE_TTL_SECONDS = 6 * 60 * 60   # 6 hours
