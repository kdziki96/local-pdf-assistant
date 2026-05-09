import os
from pathlib import Path


PDF_DIR = Path(os.getenv("PDF_DIR", "./docs"))
DATA_DIR = Path(os.getenv("DATA_DIR", "./data"))
LANGUAGE_CONFIG_PATH = Path(os.getenv("LANGUAGE_CONFIG_PATH", "./language_config.json"))
SAVED_PROMPTS_PATH = Path(os.getenv("SAVED_PROMPTS_PATH", str(DATA_DIR / "prompts.json")))
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_PATH = Path(os.getenv("QDRANT_PATH", "./data/qdrant"))
QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION", "pdf_knowledge_base")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2")
OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "embeddinggemma")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "1200"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "200"))
RETRIEVAL_CANDIDATES = int(os.getenv("RETRIEVAL_CANDIDATES", "20"))
MAX_SOURCES = int(os.getenv("MAX_SOURCES", "8"))
MIN_SOURCES = int(os.getenv("MIN_SOURCES", "1"))
SOURCE_RELATIVE_SCORE = float(os.getenv("SOURCE_RELATIVE_SCORE", "0.85"))
VECTOR_SCORE_WEIGHT = float(os.getenv("VECTOR_SCORE_WEIGHT", "0.75"))
KEYWORD_SCORE_WEIGHT = float(os.getenv("KEYWORD_SCORE_WEIGHT", "0.25"))
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "120"))
