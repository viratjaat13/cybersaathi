"""RAG + tool-calling agent for CyberSaathi."""
import os
from pathlib import Path

import chromadb
from google import genai
from google.genai import types

CHAT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
EMBED_MODEL = "gemini-embedding-001"

SYSTEM = """You are CyberSaathi, a helper on Indian cyber law.
For any legal question call search_law first and answer only from its result; cite section numbers.
If the user describes an incident, also give reporting steps (search for them).
If they ask for a complaint, call draft_complaint. Never invent facts; use [blank] for missing ones.
If the knowledge base does not cover something, say so.
Reply in the user's language (English, Hindi or Hinglish). Say this is information, not legal advice."""


class CyberSaathi:
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)
        text = Path(__file__).with_name("knowledge.md").read_text(encoding="utf-8")
        chunks = [c.strip() for c in text.split("## ") if c.strip()]   # one chunk per section
        self.db = chromadb.EphemeralClient().get_or_create_collection(
            "it_act", metadata={"hnsw:space": "cosine"})
        self.db.upsert(ids=[str(i) for i in range(len(chunks))], documents=chunks,
                       embeddings=self._embed(chunks, "RETRIEVAL_DOCUMENT"))

    def _embed(self, texts, task):
        res = self.client.models.embed_content(
            model=EMBED_MODEL, contents=texts,
            config=types.EmbedContentConfig(task_type=task))
        return [e.values for e in res.embeddings]

    def ask(self, history):
        """history = [{'role': 'user'|'assistant', 'content': str}]. Returns (answer, trace)."""
        trace = []

        def search_law(query: str) -> str:
            """Search the IT Act 2000 knowledge base. Query must be in English."""
            hits = self.db.query(query_embeddings=self._embed([query], "RETRIEVAL_QUERY"), n_results=4)
            docs = hits["documents"][0]
            trace.append(("search_law", query, docs))
            return "\n\n".join(docs)

        def draft_complaint(incident: str, date: str, amount_lost: str) -> str:
            """Create a cyber crime complaint draft. Use '[blank]' for unknown values."""
            draft = (f"To,\nThe Officer-in-Charge, Cyber Crime Cell\n\nSubject: Complaint of cyber crime\n\n"
                     f"Respected Sir/Madam,\nDate of incident: {date}\nIncident: {incident}\n"
                     f"Amount lost: {amount_lost}\n\nI request you to register my complaint and take action. "
                     f"Evidence is attached.\n\nName: [blank]\nMobile: [blank]\nSignature: [blank]")
            trace.append(("draft_complaint", incident, [draft]))
            return draft

        contents = [types.Content(role="user" if m["role"] == "user" else "model",
                                  parts=[types.Part(text=m["content"])]) for m in history]
        res = self.client.models.generate_content(
            model=CHAT_MODEL, contents=contents,
            config=types.GenerateContentConfig(system_instruction=SYSTEM,
                                               tools=[search_law, draft_complaint]))
        return res.text or "No answer was generated. Please rephrase.", trace
