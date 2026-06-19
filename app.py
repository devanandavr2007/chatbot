"""
app.py
-------
Interactive AI chatbot with text + voice input and text + speech output.

Run with:
    streamlit run app.py

Requires a .env file (see .env.example) with an OPENAI_API_KEY and/or
ANTHROPIC_API_KEY, OR keys can be entered directly in the sidebar.
"""

import os
import io
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from llm_client import get_chat_response, transcribe_audio, PERSONAS
from tts import synthesize_speech, VOICE_OPTIONS

load_dotenv()

# ----------------------------------------------------------------------
# Page config & theme
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Interactive Voice Chatbot",
    page_icon="🤖",
    layout="centered",
)

# ----------------------------------------------------------------------
# Session state init
# ----------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []  # list of {"role", "content"}
if "theme" not in st.session_state:
    st.session_state.theme = "Light"
if "pending_audio_id" not in st.session_state:
    st.session_state.pending_audio_id = None

# ----------------------------------------------------------------------
# Sidebar: settings (provider, persona, voice, theme, export)
# ----------------------------------------------------------------------
with st.sidebar:
    st.title("⚙️ Settings")

    # --- Provider & API key ---
    st.subheader("LLM Provider")
    provider = st.selectbox("Choose provider", ["Gemini", "OpenAI", "Anthropic"], index=0)

    if provider == "Gemini":
        default_key = os.getenv("GEMINI_API_KEY", "")
        model = st.selectbox("Model", ["gemini-2.5-flash", "gemini-2.5-pro"], index=0)
    elif provider == "OpenAI":
        default_key = os.getenv("OPENAI_API_KEY", "")
        model = st.selectbox("Model", ["gpt-4o-mini", "gpt-4o", "gpt-4-turbo"], index=0)
    else:
        default_key = os.getenv("ANTHROPIC_API_KEY", "")
        model = st.selectbox(
            "Model",
            ["claude-sonnet-4-6", "claude-haiku-4-5-20251001", "claude-opus-4-7"],
            index=0,
        )

    api_key = st.text_input(
        f"{provider} API Key",
        value=default_key,
        type="password",
        help="Loaded from .env if present. You can also paste a key here directly. "
             "Gemini keys are free, no credit card needed: aistudio.google.com/apikey",
    )

    # Voice input transcription uses Gemini (free, no card needed) regardless
    # of which provider is used for chat replies.
    transcribe_key = st.text_input(
        "Gemini API Key (for voice transcription)",
        value=os.getenv("GEMINI_API_KEY", default_key if provider == "Gemini" else ""),
        type="password",
        help="Voice-to-text uses Gemini, so this key is needed for the microphone "
             "feature regardless of which provider you chat with. Get a free key "
             "(no card required) at aistudio.google.com/apikey",
    )

    st.divider()

    # --- Feature 1: Persona selector ---
    st.subheader("🎭 Persona")
    persona = st.selectbox("Chatbot personality", list(PERSONAS.keys()))

    st.divider()

    # --- Feature 2: Voice selector for TTS ---
    st.subheader("🔊 Bot Voice")
    voice_choice = st.selectbox("Voice / accent", list(VOICE_OPTIONS.keys()))
    speak_replies = st.checkbox("Speak replies aloud", value=True)

    st.divider()

    # --- Feature 3: Theme toggle ---
    st.subheader("🎨 Theme")
    st.session_state.theme = st.radio("Appearance", ["Light", "Dark"], horizontal=True)

    st.divider()

    # --- Feature 4: Chat export ---
    st.subheader("💾 Export")
    if st.session_state.messages:
        transcript = "\n\n".join(
            f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages
        )
        st.download_button(
            "Download chat history (.txt)",
            data=transcript,
            file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
            mime="text/plain",
        )
    else:
        st.caption("No messages yet to export.")

    st.divider()
    if st.button("🗑️ Clear conversation"):
        st.session_state.messages = []
        st.rerun()

# ----------------------------------------------------------------------
# Theme CSS (Feature: dark/light mode)
# ----------------------------------------------------------------------
if st.session_state.theme == "Dark":
    st.markdown(
        """
        <style>
        .stApp { background-color: #0e1117; color: #fafafa; }
        </style>
        """,
        unsafe_allow_html=True,
    )

# ----------------------------------------------------------------------
# Main header
# ----------------------------------------------------------------------
st.title("🤖 Interactive Voice Chatbot")
st.caption("Chat by typing or speaking — the bot replies in text and voice.")

if not api_key:
    st.warning(f"Enter your {provider} API key in the sidebar to start chatting.")

# ----------------------------------------------------------------------
# Render existing conversation
# ----------------------------------------------------------------------
last_assistant_index = max(
    (i for i, m in enumerate(st.session_state.messages) if m["role"] == "assistant"),
    default=-1,
)

for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("audio"):
            # Only auto-play the newest bot reply; older ones just show a
            # normal player so they don't all play at once on every rerun.
            st.audio(msg["audio"], format="audio/mp3", autoplay=(i == last_assistant_index))

# ----------------------------------------------------------------------
# Core: handle a new user message (shared by text + voice paths)
# ----------------------------------------------------------------------
def handle_user_message(user_text: str):
    st.session_state.messages.append({"role": "user", "content": user_text})
    with st.chat_message("user"):
        st.markdown(user_text)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                history = [
                    {"role": m["role"], "content": m["content"]}
                    for m in st.session_state.messages
                ]
                reply = get_chat_response(provider, api_key, model, persona, history)
            except Exception as e:
                reply = f"⚠️ Error contacting {provider}: {e}"

        st.markdown(reply)

        audio_bytes = None
        if speak_replies and not reply.startswith("⚠️"):
            try:
                audio_bytes = synthesize_speech(reply, voice_choice)
            except Exception as e:
                st.caption(f"(Voice playback unavailable: {e})")

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply,
        "audio": audio_bytes,
    })


# ----------------------------------------------------------------------
# Voice input (built-in Streamlit recorder, no extra component needed)
# ----------------------------------------------------------------------
st.subheader("🎙️ Speak to the bot")
audio_value = st.audio_input("Record your message")

if audio_value is not None:
    audio_fingerprint = audio_value.getvalue()[:32]
    if st.session_state.pending_audio_id != audio_fingerprint:
        st.session_state.pending_audio_id = audio_fingerprint
        if not transcribe_key:
            st.error("Add your Gemini API key in the sidebar to use voice input (needed for transcription).")
        else:
            with st.spinner("Transcribing..."):
                try:
                    transcribed_text = transcribe_audio(transcribe_key, audio_value.getvalue())
                    st.success(f"Heard: \"{transcribed_text}\"")
                    if api_key:
                        handle_user_message(transcribed_text)
                        st.rerun()
                except Exception as e:
                    st.error(f"Transcription failed: {e}")

# ----------------------------------------------------------------------
# Text input
# ----------------------------------------------------------------------
text_prompt = st.chat_input("Type your message here...")
if text_prompt and api_key:
    handle_user_message(text_prompt)
    st.rerun()
elif text_prompt and not api_key:
    st.error(f"Add your {provider} API key in the sidebar first.")
