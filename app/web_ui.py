import streamlit as st
from app.agent import Agent

# -----------------------------
# Page config
# -----------------------------
st.set_page_config(
    page_title="Gemini Web-RAG MCP Bot",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Gemini Web-RAG MCP Bot")
st.caption("Streaming • Web-RAG • MCP-powered")

# -----------------------------
# Session state
# -----------------------------
if "agent" not in st.session_state:
    st.session_state.agent = Agent()

if "messages" not in st.session_state:
    st.session_state.messages = []

agent = st.session_state.agent

# -----------------------------
# Display chat history
# -----------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# -----------------------------
# Chat input
# -----------------------------
user_input = st.chat_input("Ask anything...")

if user_input:
    # Show user message
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )
    with st.chat_message("user"):
        st.markdown(user_input)

    # Assistant streaming response
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        streamed_text = ""

        for token in agent.chat_stream(user_input):
            streamed_text += token
            response_placeholder.markdown(streamed_text)

    # Save assistant message
    st.session_state.messages.append(
        {"role": "assistant", "content": streamed_text}
    )
