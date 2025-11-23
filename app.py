import streamlit as st
import sys
import os

# Ensure project root is in python path
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from config.config import Config
from models.llm import get_openai_model
from utils.rag_utils import process_document_to_chroma, format_docs
from utils.search_utils import perform_web_search
from langchain_core.messages import SystemMessage, HumanMessage

# --- Application Configuration ---
st.set_page_config(
    page_title="Eco-Action Assistant", 
    page_icon="🌍", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- State Management ---
if "messages" not in st.session_state:
    st.session_state.messages = []

if "retriever" not in st.session_state:
    st.session_state.retriever = None

# --- Security: API Key Handling ---
# Prioritize Environment Variable -> Fallback to User Input
api_key = Config.get_api_key()

if not api_key:
    if "user_api_key" in st.session_state:
        api_key = st.session_state.user_api_key

# --- Sidebar Interface ---
with st.sidebar:
    st.title("🌱 Eco Settings")
    
    # Secure Input for BYOK (Bring Your Own Key)
    if not api_key:
        st.warning("🔑 API Key Required")
        user_key_input = st.text_input(
            "Enter OpenAI API Key", 
            type="password", 
            help="Your key is not stored permanently. Get one from platform.openai.com"
        )
        if user_key_input:
            st.session_state.user_api_key = user_key_input
            api_key = user_key_input
            st.rerun()
    else:
        st.success("✅ API Key Active")

    st.markdown("---")
    
    # RAG Upload Section
    st.markdown("### 1. Upload Knowledge")
    st.info("Upload scientific reports (PDF) to ground the AI in facts.")
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])
    
    if uploaded_file and st.session_state.retriever is None:
        if not api_key:
            st.error("⚠️ Please enter an API Key first.")
        else:
            with st.spinner("Processing Document..."):
                try:
                    st.session_state.retriever = process_document_to_chroma(uploaded_file, api_key)
                    st.success("📚 Knowledge Base Ready!")
                except RuntimeError as e:
                    st.error(f"Processing Failed: {str(e)}")
                except Exception as e:
                    st.error(f"Unexpected Error: {str(e)}")

    st.markdown("---")
    
    # UI Customization
    st.markdown("### 2. Response Style")
    response_mode = st.radio(
        "Choose Output Mode:", 
        ["Concise (Actionable)", "Detailed (Educational)"]
    )
    
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

# --- Main Chat Interface ---
st.title("🌍 Eco-Action Lifestyle Assistant")

# Gatekeeper: Block usage if no key
if not api_key:
    st.info("👈 Please enter your OpenAI API Key in the sidebar to start.")
    st.stop()

# Render Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle User Input
if prompt := st.chat_input("Ask about sustainability..."):
    # 1. Append User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    context_text = ""
    source_info = ""

    # 2. Context Retrieval (RAG + Search)
    with st.spinner("Analyzing sources..."):
        # A. Check Internal Knowledge Base (RAG)
        if st.session_state.retriever:
            try:
                retrieved_docs = st.session_state.retriever.invoke(prompt)
                if retrieved_docs:
                    rag_content = format_docs(retrieved_docs)
                    context_text += f"\n\n[SCIENTIFIC CONTEXT FROM PDF]:\n{rag_content}"
                    source_info += " 📘 Checked Uploaded PDF."
            except Exception as e:
                st.warning(f"⚠️ RAG Retrieval warning: {str(e)}")

        # B. Check External Web (Search)
        search_results = perform_web_search(prompt)
        if search_results and "unavailable" not in search_results:
            context_text += f"\n\n[LIVE WEB SEARCH RESULTS]:\n{search_results}"
            source_info += " 🌐 Checked Live Web."

    # 3. Prompt Engineering
    mode_instruction = (
        "Be extremely concise, bulleted, and actionable." 
        if "Concise" in response_mode 
        else "Be detailed, educational, and cite your sources."
    )
    
    system_prompt = f"""
    You are 'Eco-Action', an expert sustainability consultant.
    
    GOAL: Answer the user's question by synthesizing the provided context.
    
    RULES:
    1. PRIORITIZE: Use [SCIENTIFIC CONTEXT] for core facts and science.
    2. AUGMENT: Use [LIVE WEB SEARCH RESULTS] for locations, prices, and news.
    3. TONE: {mode_instruction}
    4. HONESTY: If the answer isn't in the context, admit it or use general knowledge but label it as such.
    
    CONTEXT DATA:
    {context_text}
    """

    # 4. Generate Response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        try:
            llm = get_openai_model(api_key)
            messages = [
                SystemMessage(content=system_prompt), 
                HumanMessage(content=prompt)
            ]
            
            response = llm.invoke(messages)
            full_response = response.content 
            
            # Append Footer
            if source_info:
                full_response += f"\n\n---\n*{source_info}*"
                
            message_placeholder.markdown(full_response)
            st.session_state.messages.append({"role": "assistant", "content": full_response})
        
        except ValueError as e:
             st.error(f"Configuration Error: {str(e)}")
        except Exception as e:
            if "Incorrect API key" in str(e):
                st.error("🛑 Invalid API Key. Please check your key.")
            else:
                st.error(f"An unexpected error occurred: {str(e)}")