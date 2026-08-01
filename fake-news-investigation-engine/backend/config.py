import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")

# Database
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = "fake_news_engine"

# Model Configuration
# NOTE: "gemini-pro" has been retired by Google. Use a currently supported model.
MODEL_NAME = os.getenv("GEMINI_MODEL_NAME", "gemini-2.5-flash")
CLASSIFIER_MODEL_PATH = os.getenv("CLASSIFIER_MODEL_PATH", "./data/models/trained_model.pkl")

# CORS
ALLOWED_ORIGINS = [
    o.strip() for o in os.getenv(
        "ALLOWED_ORIGINS", "http://localhost:3000,http://localhost:5173"
    ).split(",") if o.strip()
]

# Settings
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
CONFIDENCE_THRESHOLD = 0.6
GEMINI_TIMEOUT_SECONDS = 30
GEMINI_MAX_RETRIES = 2

# RAG Configuration
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
RETRIEVAL_K = 5
