import os
import tempfile
from typing import Optional
from langchain_core.vectorstores import VectorStoreRetriever
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from models.embeddings import get_embedding_model

def process_document_to_chroma(uploaded_file, api_key: str) -> VectorStoreRetriever:
    """
    Ingests a PDF file, splits it into chunks, and creates a Vector Store.

    Args:
        uploaded_file: StreamlitUploadedFile object.
        api_key (str): User's API key for embedding generation.

    Returns:
        VectorStoreRetriever: Interface for querying the vector database.
    """
    temp_file_path: Optional[str] = None
    
    try:
        if uploaded_file.size == 0:
            raise RuntimeError("Uploaded file is empty.")

        # 1. Securely save the uploaded file to a temporary location
        # delete=False is required for cross-platform compatibility (Windows locks files)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            temp_file.write(uploaded_file.read())
            temp_file_path = temp_file.name

        # 2. Load the PDF
        try:
            loader = PyPDFLoader(temp_file_path)
            docs = loader.load()
        except Exception as e:
            raise RuntimeError(f"Failed to parse PDF. Ensure it is a valid document. Error: {e}")

        if not docs:
            raise RuntimeError("No text content found in the PDF.")

        # 3. Split text for efficient retrieval
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000, 
            chunk_overlap=200,
            separators=["\n\n", "\n", " ", ""]
        )
        splits = text_splitter.split_documents(docs)

        # 4. Generate Embeddings
        embedding_function = get_embedding_model(api_key)

        # 5. Create Vector Store (In-Memory for session isolation)
        vectorstore = Chroma.from_documents(
            documents=splits,
            embedding=embedding_function,
            collection_name="eco_knowledge_base"
        )
        
        return vectorstore.as_retriever(search_kwargs={"k": 3})

    except Exception as e:
        raise RuntimeError(str(e))
        
    finally:
        # 6. Strict Cleanup: Always remove the temp file
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception:
                pass # Best effort cleanup

def format_docs(docs) -> str:
    """Helper to join retrieved documents into a single context string."""
    return "\n\n".join(doc.page_content for doc in docs)