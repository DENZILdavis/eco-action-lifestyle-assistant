from langchain_openai import ChatOpenAI
from langchain_core.language_models.chat_models import BaseChatModel
from config.config import Config

def get_openai_model(api_key: str, temperature: float = 0.7) -> BaseChatModel:
    """
    Initialize the OpenAI Chat Model with dynamic API Key injection.

    Args:
        api_key (str): The user's OpenAI API key.
        temperature (float): The creativity setting for the model (0.0 - 1.0).

    Returns:
        BaseChatModel: Configured LangChain chat object.

    Raises:
        ValueError: If API key is empty.
        RuntimeError: If model initialization fails.
    """
    if not api_key:
        raise ValueError("API Key is missing. Cannot initialize model.")
        
    try:
        llm = ChatOpenAI(
            model=Config.LLM_MODEL_NAME,
            temperature=temperature,
            api_key=api_key
        )
        return llm
    except Exception as e:
        raise RuntimeError(f"Failed to initialize AI Model: {str(e)}")