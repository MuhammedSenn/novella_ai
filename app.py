import json
import os

import streamlit as st
from langchain_core.messages import HumanMessage

from src.graph import create_graph

st.set_page_config(page_title="Novella AI", page_icon="📚", layout="wide")


def clean_response(content):
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        full_text = ""
        for part in content:
            if isinstance(part, dict) and "text" in part:
                full_text += part["text"]
        return full_text
    return str(content)


def load_reading_list():
    file_path = "my_reading_list.json"
    if os.path.exists(file_path):
        try:
            with open(file_path, encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return []


with st.sidebar:
    st.header("📖 Kütüphanem")
    st.markdown("---")
    reading_list = load_reading_list()
    if reading_list:
        for book in reading_list:
            st.write(f"🔹 {book}")
    else:
        st.info("Listeniz boş.")
    st.markdown("---")
    if st.button("Listeyi Yenile 🔄"):
        st.rerun()

st.title("📚 Novella AI")
st.markdown("### Kişisel Edebiyat Asistanınız")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "app" not in st.session_state:
    st.session_state.app = create_graph()

config = {"configurable": {"thread_id": "streamlit_user_1"}}

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(clean_response(message["content"]))

if prompt := st.chat_input("Bir kitap önerisi isteyin..."):
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        try:
            inputs = {"messages": [HumanMessage(content=prompt)]}
            result = st.session_state.app.invoke(inputs, config=config)
            last_message = result["messages"][-1]
            agent_response = clean_response(last_message.content)
            message_placeholder.markdown(agent_response)
        except Exception as e:
            agent_response = "Üzgünüm, teknik bir hata oluştu. Lütfen tekrar deneyin."
            st.error(f"Hata detayı: {e}")

    st.session_state.messages.append({"role": "assistant", "content": agent_response})

    if any(k in prompt.lower() for k in ["ekle", "sil", "liste", "add", "remove"]):
        st.rerun()
