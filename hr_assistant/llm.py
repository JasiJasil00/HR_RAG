# from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from hr_assistant import config
from hr_assistant.logger import get_logger

logger = get_logger(__name__)


def get_llm():
    """Return the main HR model through LiteLLM Proxy."""
    logger.info(
        "Initializing LLM model '%s' through LiteLLM",
        config.LLM_MODEL_NAME,
    )
    # return ChatGroq(model=config.LLM_MODEL_NAME, temperature=0)

    return ChatOpenAI(
        model=config.LLM_MODEL_NAME,
        temperature=0,
        base_url=config.LITELLM_BASE_URL,
        api_key=config.LITELLM_API_KEY,
    )
