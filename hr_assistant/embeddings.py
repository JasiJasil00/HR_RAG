from langchain_community.embeddings import JinaEmbeddings
from hr_assistant import config


def get_embeddings_model():
    """retuen a jina embeddings model. reads JINA_API_KEY from the environment."""
    return JinaEmbeddings(model_name=config.EMBEDDING_MODEL_NAME)
