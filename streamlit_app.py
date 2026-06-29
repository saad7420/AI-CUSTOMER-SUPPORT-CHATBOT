

import streamlit as st
import requests

API_BASE = "http://localhost:8000/api/v1"

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Customer Support",
    page_icon="💬",
    layout="centered",
)

st.title("💬 AI Customer Support")
st.caption("Powered by LangChain + Groq (llama3-8b-8192)")

# ── Session state ─────────────────────────────────────────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []


# ── Helpers ───────────────────────────────────────────────────────────────────
def start_session(user_id: str) -> str:
    resp = requests.post(f"{API_BASE}/sessions", json={"user_id": user_id}, timeout=10)
    resp.raise_for_status()
    return resp.json()["session_id"]


def send_message(session_id: str, message: str) -> str:
    resp = requests.post(
        f"{API_BASE}/sessions/{session_id}/messages",
        json={"message": message},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["reply"]


def load_history(session_id: str) -> list[dict]:
    resp = requests.get(f"{API_BASE}/sessions/{session_id}/history", timeout=10)
    resp.raise_for_status()
    return resp.json()


# ── Sidebar – session control ─────────────────────────────────────────────────
with st.sidebar:
    st.header("Session")
    user_id = st.text_input("Your user ID", value="user_123")

    if st.button("Start new session", use_container_width=True):
        try:
            sid = start_session(user_id)
            st.session_state.session_id = sid
            st.session_state.messages = []
            st.success(f"Session started!\n`{sid}`")
        except Exception as e:
            st.error(f"Could not connect to backend:\n{e}")

    if st.session_state.session_id:
        st.divider()
        st.markdown(f"**Active session**\n\n`{st.session_state.session_id}`")

        if st.button("Load history", use_container_width=True):
            try:
                history = load_history(st.session_state.session_id)
                st.session_state.messages = [
                    {"role": "user" if m["role"] == "human" else "assistant",
                     "content": m["content"]}
                    for m in history
                ]
            except Exception as e:
                st.error(str(e))

    st.divider()
    st.caption("Backend: " + API_BASE)


# ── Chat area ─────────────────────────────────────────────────────────────────
if not st.session_state.session_id:
    st.info("Enter your user ID and click **Start new session** to begin.")
    st.stop()

# Render existing messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Input
if prompt := st.chat_input("Type your question…"):
    # Validate length
    if len(prompt.strip()) == 0:
        st.warning("Please enter a message.")
        st.stop()
    if len(prompt) > 2000:
        st.warning("Message too long (max 2000 characters).")
        st.stop()

    # Show user message immediately
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call API
    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                reply = send_message(st.session_state.session_id, prompt)
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})

            except requests.exceptions.HTTPError as e:
                try:                    
                    detail = e.response.json().get("detail", str(e))
                except Exception:
                    detail = f"Server returned status {e.response.status_code}: {e.response.text[:100]}"
                st.error(f"API error: {detail}")
            except Exception as e:
                st.error(f"Could not reach backend: {e}")
