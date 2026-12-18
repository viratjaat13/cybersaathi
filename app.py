import os

import streamlit as st
from dotenv import load_dotenv

from agent import CyberSaathi

load_dotenv()
st.set_page_config(page_title="CyberSaathi", page_icon="🛡️")
st.title("🛡️ CyberSaathi")
st.write("Cyber fraud hua ya IT Act samajhna hai? Apni problem likhiye.")


@st.cache_resource(show_spinner="Knowledge base ban raha hai...")
def load_agent(key):
    return CyberSaathi(key)


key = os.getenv("GEMINI_API_KEY")
if not key:
    st.error("GEMINI_API_KEY nahi mili. .env file mein key daalkar app restart karein.")
    st.stop()

with st.sidebar:
    st.error("Paisa kat gaya? Turant 1930 par call karein.")
    st.link_button("cybercrime.gov.in", "https://cybercrime.gov.in")
    example = None
    for q in ["Kisi ne OTP lekar mere account se 5000 nikal liye",
              "Meri fake Instagram profile bana di gayi hai",
              "What is Section 66A?"]:
        if st.button(q):
            example = q
    if st.button("Clear chat"):
        st.session_state.messages = []

messages = st.session_state.setdefault("messages", [])


def show_trace(trace):
    for i, (tool, query, docs) in enumerate(trace):
        with st.expander(f"Agent ne {tool} use kiya"):
            st.caption(query)
            for d in docs:
                st.text(d)
            if tool == "draft_complaint":
                st.download_button("Download complaint", docs[0], "complaint.txt",
                                   key=f"dl{len(messages)}_{i}_{id(docs)}")


for m in messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        show_trace(m.get("trace", []))

prompt = st.chat_input("Yahan likhiye...") or example
if prompt:
    messages.append({"role": "user", "content": prompt})
    st.chat_message("user").markdown(prompt)
    try:
        with st.spinner("Soch raha hoon..."):
            answer, trace = load_agent(key).ask(messages)
        messages.append({"role": "assistant", "content": answer, "trace": trace})
        st.rerun()
    except Exception as e:
        messages.pop()
        st.error(f"Request fail hui. API key, internet ya free limit check karein.\n\n{e}")
