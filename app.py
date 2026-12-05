from pathlib import Path
from urllib.parse import urlparse

import requests
import streamlit as st
from dotenv import load_dotenv

from utils.audio_processor import process_input

load_dotenv(Path(__file__).resolve().with_name(".env"))


def is_youtube_url(value: str) -> bool:
    parsed = urlparse(value.strip())
    host = (parsed.hostname or "").lower()
    return parsed.scheme in {"http", "https"} and (
        host == "youtube.com"
        or host.endswith(".youtube.com")
        or host == "youtu.be"
        or host.endswith(".youtu.be")
    )


def transcribe_video(url: str, language: str) -> str:
    chunks = process_input(url)

    # Import after loading .env because the transcriber reads its API key at import time.
    from core.transcriber import transcribe_all

    return transcribe_all(chunks, language=language)


st.set_page_config(
    page_title="Video Transcript",
    page_icon="❤️‍🩹",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    :root {
        color-scheme: dark;
        --page: #191816;
        --surface: #22211f;
        --border: #3a3834;
        --text: #eeeae2;
        --muted: #a7a198;
        --accent: #d97757;
    }

    .stApp {
        background:
            radial-gradient(ellipse at 50% 0%, #292622 0%, var(--page) 58%);
        color: var(--text);
        font-family: ui-sans-serif, system-ui, "Segoe UI", sans-serif;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 860px;
        padding-top: 3.5rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3 {
        color: var(--text);
        font-family: ui-serif, "Iowan Old Style", "Palatino Linotype",
            "Book Antiqua", Georgia, serif;
        letter-spacing: -0.025em;
    }

    .eyebrow {
        color: var(--accent);
        font-size: 0.76rem;
        font-weight: 650;
        letter-spacing: 0.14em;
        text-transform: uppercase;
    }

    .intro, [data-testid="stCaptionContainer"] {
        color: var(--muted);
    }

    [data-testid="stTextInput"] input {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 0.8rem;
        color: var(--text);
        min-height: 3rem;
    }

    [data-testid="stTextInput"] input:focus {
        border-color: var(--accent);
        box-shadow: 0 0 0 1px var(--accent);
    }

    div.stButton > button[kind="primary"] {
        background: var(--accent);
        border: 1px solid var(--accent);
        border-radius: 0.8rem;
        color: #171411;
        font-weight: 650;
        min-height: 2.9rem;
    }

    div.stButton > button[kind="primary"]:hover {
        background: #e48665;
        border-color: #e48665;
        color: #171411;
    }

    [data-testid="stCode"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 0.9rem;
    }

    [data-testid="stCode"] pre {
        color: var(--text);
        font-family: ui-serif, "Iowan Old Style", "Palatino Linotype",
            "Book Antiqua", Georgia, serif !important;
        font-size: 1rem;
        line-height: 1.75;
        white-space: pre-wrap;
        overflow-wrap: anywhere;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<p class="eyebrow">Transcript only</p>', unsafe_allow_html=True)
st.title("Turn a video into text.")
st.markdown(
    '<p class="intro">Paste a YouTube link to create and copy its transcript.</p>',
    unsafe_allow_html=True,
)

with st.form("transcript_form"):
    youtube_url = st.text_input(
        "YouTube URL",
        placeholder="https://www.youtube.com/watch?v=...",
    )
    transcription_mode = st.radio(
        "Transcription mode",
        options=[
            "Whisper · original language",
            "Sarvam · Hindi/Hinglish to English",
        ],
        horizontal=True,
    )
    submitted = st.form_submit_button(
        "Generate transcript",
        type="primary",
        use_container_width=True,
    )

if submitted:
    url = youtube_url.strip()
    if not is_youtube_url(url):
        st.error("Enter a valid YouTube video URL.")
    else:
        st.session_state.pop("transcript", None)
        st.session_state.pop("transcript_url", None)
        st.session_state.pop("transcript_mode", None)
        language = (
            "english"
            if transcription_mode == "Whisper · original language"
            else "hinglish"
        )
        try:
            with st.spinner("Downloading audio and transcribing…"):
                transcript = transcribe_video(url, language)
        except (RuntimeError, requests.RequestException) as error:
            st.error(f"Transcript generation failed: {error}")
        else:
            st.session_state["transcript"] = transcript
            st.session_state["transcript_url"] = url
            st.session_state["transcript_mode"] = transcription_mode

transcript_matches_input = (
    st.session_state.get("transcript_url") == youtube_url.strip()
    and st.session_state.get("transcript_mode") == transcription_mode
)

if transcript_matches_input:
    transcript = st.session_state["transcript"]
    st.divider()
    st.subheader("Transcript")
    if transcript:
        st.caption("Use the copy button in the transcript block to copy all text.")
        st.code(transcript, language=None, wrap_lines=True, height=480)
    else:
        st.warning("No transcript text was returned for this video.")
