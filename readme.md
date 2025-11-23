# 🌍 Eco-Action Lifestyle Assistant

## 📋 Use Case Objective

The "Eco-Action Lifestyle Assistant" addresses the "Green Gap"—the disconnect between complex global climate science and local, actionable individual choices.

- It serves as a hybrid intelligence layer that:

- **Educates** users using grounded scientific data (RAG).

- **Empowers** users with real-time local information (Web Search).

- **Adapts** to user needs via concise or detailed response modes.

## 🚀 Features

- **RAG Engine:** Ingests and processes scientific PDFs (e.g., IPCC Reports) using LangChain and ChromaDB.

- **Live Web Search:** Fetches real-time market data and local info using DuckDuckGo.

- **Secure BYOK Architecture:** "Bring Your Own Key" pattern for API security.

- **Adaptive UI:** Toggle between Actionable (Concise) and Educational (Detailed) modes.

## 🛠️ Tech Stack

- **Frontend:** Streamlit

- **LLM Orchestration:** LangChain

- **Vector Store:** ChromaDB

- **Model Provider:** OpenAI (GPT-4o)

## ⚙️ Installation

**Clone the repository:**
```python
git clone <repository-url>
```

**Install dependencies:**
```python
pip install -r requirements.txt
```

**Run the application:**
```python
streamlit run app.py
```

## 🔐 Security Note

This project adheres to strict security standards. API keys are never hardcoded.

- **Local Dev:** Set OPENAI_API_KEY in a .env file.

- **Public Demo:** Enter your key securely in the UI sidebar (Session-scoped only).