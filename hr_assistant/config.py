"""all settings for the app live here, in one place."""

import os
from dotenv import load_dotenv

load_dotenv()

## ENV VAR / SECRET

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
JINA_API_KEY = os.getenv("JINA_API_KEY")

## GUARD MODEL
GUARD_MODEL_NAME = "openai/gpt-oss-safeguard-20b"

## TRACING

LANGSMITH_TRACING = os.getenv("LANGSMITH_TRACING", "false")
LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY")
LANGSMITH_AGENT_ID = os.getenv("LANGSMITH_AGENT_ID")
LANGSMITH_AGENT_ENVIRONMENT = os.getenv("LANGSMITH_AGENT_ENVIRONMENT", "local")

## DEFINE DATA PATH / VECTOR STORE

DATA_FILE_PATH = os.path.join("data", "hr_policy.txt")

## VECTOR STORE

QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "hr_policy")
QDRANT_PORT = os.getenv("QDRANT_PORT", 443)

## MODELS
# LLM AND EMBEDING MODEL
# LLM_MODEL_NAME = "openai/gpt-oss-120b"
EMBEDDING_MODEL_NAME = "jina-embeddings-v5.1-omni-small"

# gateway
LITELLM_API_KEY = os.getenv("LITELLM_API_KEY")
LITELLM_BASE_URL = os.getenv("LITELLM_BASE_URL", "http://localhost:4000")

## MODELS

LLM_MODEL_NAME = os.getenv("LLM_MODEL_NAME", "hrpolicy")

## CHUNK / TEXT SPLITTING CONFIG
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# RETRIEVAL RESULTS
TOP_K_RESULTS = 3

## SYSTEM INSTRUCTIONS
SYSTEM_PROMPT = (
    "You are a friendly HR assistant. Always use the search_hr_policy tool to look up "
    "facts before answering. If the answer isn't in the search results, say you don't know "
    "instead of guessing."
)


def check_api_keys() -> None:
    """Stop early with a clear message if a required API key is missing."""
    if not GROQ_API_KEY:
        raise ValueError("Missing GROQ_API_KEY")

    if not LITELLM_API_KEY:
        raise ValueError("Missing LITELLM_API_KEY")

    if not JINA_API_KEY:
        raise ValueError("Missing JINA_API_KEY")