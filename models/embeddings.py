from langchain_openai import OpenAIEmbeddings
from langchain_core.embeddings import Embeddings
from config.config import Config

def get_embedding_model(api_key: str) -> Embeddings:
    """
    Initialize the OpenAI Embedding Model.

    Args:
        api_key (str): The user's OpenAI API key.

    Returns:
        Embeddings: Configured LangChain embeddings object.
    """
    if not api_key:
        raise ValueError("API Key is missing.")

    try:
        embeddings = OpenAIEmbeddings(
            model=Config.EMBEDDING_MODEL_NAME,
            api_key=api_key
        )
        return embeddings
    except Exception as e:
        raise RuntimeError(f"Failed to initialize Embedding Model: {str(e)}")