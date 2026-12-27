from langchain_community.document_loaders import TextLoader
from hr_assistant import config


def load_document(file_path: str = config.DATA_FILE_PATH):
    """Load .txt file and return its as a list of langchain Document objects."""
    loader = TextLoader(file_path)
    return loader.load()
