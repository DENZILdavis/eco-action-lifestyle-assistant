import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from a .env file if it exists
load_dotenv()

class Config:
    """
    Central configuration class to manage environment variables and model settings.
    Follows the singleton pattern for static configuration access.
    """
    # Try to get from environment, but don't fail yet if missing
    _OPENAI_API_KEY: Optional[str] = os.getenv("OPENAI_API_KEY")
    
    # Model Configurations
    LLM_MODEL_NAME: str = "gpt-4o"
    EMBEDDING_MODEL_NAME: str = "text-embedding-3-small"
    CHROMA_PERSIST_DIRECTORY: str = "./chroma_db"
    
    @classmethod
    def get_api_key(cls) -> Optional[str]:
        """
        Securely retrieve the API key from the environment.
        Returns None if not found, triggering the UI prompt.
        """
        return cls._OPENAI_API_KEY