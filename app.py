# Streamlit chat interface for the agent (first version)
import streamlit as st
from google.genai import types

import config 
import memory
from agent import compact_history, friendly_error, run_agent, trim_history

st.set_page_config(page_title="AI Agent", page_icon="🤖")
st.title("🤖 Ai Agent")

if config.DEMO_MODE:
    st.info(
        "Demo mode: chats are not saved, and only safe tools are available"
        f"(time, calculator, web search). Limit:  {config.MAX_DEMO_MESSAGES} messages."
    )

def new_chat():
    st.session_state.session_id = None
    st.session_state.history = []

def open_chat(session_id):
    messages = memory.load_messages(session_id, limit=config.MAX_MESSAGES)
    st.session_state.session_id = session_id
    st.session_state.history = trim_history(messages, config.MAX_MESSAGES)

def render_content(content):
    """Show one saved message: text, tool calls and tool results."""
    role = "user" if content.role == "user" else "assistant"
    for part in content.parts or []:
        if part.text:
            with st.chat_message(role):
                st.write(part.text)
        elif part.function_call:
            with st.chat_message("assistant"):
                with st.expander(f"🔧 Used tool: {part.function_call.name}"):
                    st.json(dict(part.function_call.args or {}))
        elif part.function_response:
            with st.chat_message("assistant"):
                with st.expander(f"📄 Result from {part.function_response.name}"):
                    result = (part.function_response.response or {}).get("result", "")
                    st.code(str(result)[:1000])

if "history" not in st.session_state:
    new_chat()
    st.session_state.count = 0

# Sidebar: new chat and past chats
with st.sidebar:
    st.header("Chats")
    if st.button("➕ New chat"):
        new_chat()
        st.rerun()
    if not config.DEMO_MODE:
        for item in memory.list_sessions()[:15]:
            if st.button(item["title"], key=f"chat_{item['id']}"):
                open_chat(item["id"])
                st.rerun()

# Show the current chat
for content in st.session_state.history:
    render_content(content)

# Handle a new message
prompt = st.chat_input("Ask the agent something...")
if prompt:
    if len(prompt) > config.MAX_INPUT_CHARS:
        st.warning(f"Messages too long (limit {config.MAX_INPUT_CHARS} characters).")
        st.stop()
    if config.DEMO_MODE and st.session_state.count >= config.MAX_DEMO_MESSAGES:
        st.warning("Demo limit reached. Run the project locally to use it without limits.")
        st.stop()
    st.session_state.count += 1

    history = compact_history(st.session_state.history)
    
    if not config.DEMO_MODE and st.session_state.session_id is None:
        st.session_state.session_id = memory.create_session(prompt[:40])
    session_id = st.session_state.session_id

    checkpoint = len(history)
    history.append(types.Content(role="user", parts=[types.Part(text=prompt)]))
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        steps_area = st.container()

        def on_step(info):
            with steps_area:
                with st.expander(f"🔧 {info['name']}"):
                    st.json(info["args"])
                    st.code(info["result"][:1000])

        with st.spinner("Thinking..."):
            try:
                answer = run_agent(history, on_step=on_step)
                if not config.DEMO_MODE:
                    for content in history[checkpoint:]:
                        memory.save_message(session_id, content)
            except Exception as error:
                answer = f"Something went wrong: {error}"
                del history[checkpoint:]
        st.write(answer)

    st.session_state.history = trim_history(history, config.MAX_MESSAGES)





