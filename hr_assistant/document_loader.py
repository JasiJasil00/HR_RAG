from langchain_community.document_loaders import TextLoader
from hr_assistant import config
from hr_assistant.logger import get_logger

logger = get_logger(__name__)


def load_document(file_path: str = config.DATA_FILE_PATH):
    """Load .txt file and return its as a list of langchain Document objects."""
    logger.info(f"Loading document from '%s'", file_path)
    loader = TextLoader(file_path)
    documents = loader.load()
    logger.info("Loaded %d document(s)", len(documents))
    return documents
