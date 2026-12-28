# Streamlit chat interface for the agent (first version)
import streamlit as st
from google.genai import types

import config 
import memory
from agent import run_agent, trim_history

st.set_page_config(page_title="AI Agent", page_icon="🤖")
st.title("🤖 Ai Agent")

if "session_id" not in st.session_state:
    st.session_state.session_id = memory.create_session("Web chat")
    st.session_state.history = []

history = st.session_state.history

# Show the earlier messages

for content in history:
    text = "".join(part.text or "" for part in (content.parts or []))
    if text.strip():
        role = "user" if content.role == "user" else "assistant"
        with st.chat_message(role):
            st.write(text)

# Handle a new message
prompt = st.chat_input("Ask the agent something...")
if prompt:
    checkpoint = len(history)
    history.append(types.Content(role="user", parts=[types.Part(text=prompt)]))
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                answer = run_agent(history)
                for content in history[checkpoint:]:
                    memory.save_message(st.session_state.session_id, content)
            except Exception as error:
                answer = f"Something went wrong: {error}"
                del history[checkpoint:]
        st.write(answer)

    st.session_state.history = trim_history(history, config.MAX_MESSAGES)