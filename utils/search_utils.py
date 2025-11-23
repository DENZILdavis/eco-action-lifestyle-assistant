from typing import Union, Dict
from langchain_community.tools import DuckDuckGoSearchRun

def perform_web_search(query: str) -> str:
    """
    Performs a safe, privacy-focused web search using DuckDuckGo.

    Args:
        query (str): The user's search query.

    Returns:
        str: Search results or error message.
    """
    try:
        if not query or len(query.strip()) == 0:
            return "Empty search query."

        search_tool = DuckDuckGoSearchRun()
        results = search_tool.invoke(query)
        
        if not results:
             return "No relevant web results found."
             
        return results
        
    except Exception as e:
        # Fail gracefully without crashing the app
        return f"Web search temporarily unavailable: {str(e)}"