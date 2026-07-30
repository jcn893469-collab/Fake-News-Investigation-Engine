import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")

# Database
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")
MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = "fake_news_engine"

# Model Configuration
MODEL_NAME = "gemini-pro"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CLASSIFIER_MODEL = "distilbert-base-uncased-finetuned-sst-2-english"

# Settings
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
CONFIDENCE_THRESHOLD = 0.6

# RAG Configuration
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
RETRIEVAL_K = 5
