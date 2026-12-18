# CyberSaathi

## Submission
**Project Title:** CyberSaathi: AI Agent for Indian Cyber Law Help

**Project Description:** Many people do not know which law applies to online fraud or how to report it. CyberSaathi is a chat app where a user describes the problem in Hinglish, Hindi or English. A Gemini agent decides which tool to use: it searches an IT Act 2000 knowledge base (RAG) to explain the relevant sections and reporting steps, or creates a complaint draft. The app shows the retrieved text so answers can be checked.

**Tech Used:** RAG, AI agent with tool calling, Gemini API (gemini-3.8-flash, gemini-embedding-001), google-genai SDK, ChromaDB, Streamlit, Python, python-dotenv.

## Run
1. Get a free key from Google AI Studio.
2. `python -m venv venv` then activate it (Windows: `venv\Scripts\activate`).
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and paste your key.
5. `streamlit run app.py`

## How it works (viva)
- **Chunking:** knowledge.md is split at each `##` heading, one chunk per topic.
- **Embedding:** each chunk becomes a vector and is stored in ChromaDB (in memory).
- **Retrieval:** the query vector is compared by cosine similarity; the top 4 chunks are returned.
- **Agent:** Gemini gets two Python functions as tools and chooses when to call them.
- **Why RAG?** Answers come from our text, which reduces made-up sections.
- **Why not a plain chatbot?** It retrieves and takes actions using tools.
- **Errors and keys:** try/except in app.py; the key stays in `.env`.
- **Limitations:** small hand-written summary of the Act, not legal advice.
- **Future scope:** load the full Act PDF, add voice input.
