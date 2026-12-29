import os
from langchain_community.vectorstores import FAISS
from hr_assistant import config
from hr_assistant.embeddings import get_embeddings_model
from hr_assistant.logger import get_logger

logger = get_logger(__name__)


# build_vector_store
def build_vector_store(chunks):
    """Embed every chunkand build a searchable FAISS index in memory."""
    logger.info("Building vector store from %d chunks.....", len(chunks))
    vector_store = FAISS.from_documents(chunks, get_embeddings_model())
    logger.info("FIASS index built in memory")
    return vector_store


## save vector_store
def save_vector_store(vector_store):
    """Save the FAISS index to disk.
    so we don't have to rebuild it every time."""
    vector_store.save_local(config.VECTOR_STORE_PATH)
    logger.info("FAISS index saved to '%s'", config.VECTOR_STORE_PATH)


def load_vector_store():
    """Load the FAISS index from disk."""
    logger.info("Loading FAISS index from '%s'", config.VECTOR_STORE_PATH)
    if not os.path.exists(config.VECTOR_STORE_PATH):
        raise FileNotFoundError(
            f"Vector store not found at {config.VECTOR_STORE_PATH}. Please build it first."
        )
    return FAISS.load_local(
        config.VECTOR_STORE_PATH,
        get_embeddings_model(),
        allow_dangerous_deserialization=True,
    )


def vector_store_exists() -> bool:
    """Check if the FAISS index exists on disk."""
    return os.path.exists(os.path.join(config.VECTOR_STORE_PATH, "index.faiss"))


def get_retriever(vector_store, k: int = config.TOP_K_RESULTS):
    """TURN a vector store into a retriever that returnsthe top-kmatching chunks."""
    logger.info("Creating retriever with top-k=%d", k)
    return vector_store.as_retriever(search_kwargs={"k": k})
