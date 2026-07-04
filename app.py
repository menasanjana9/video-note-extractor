"""
Video Note Extractor
---------------------
A Streamlit web app that converts long videos (YouTube links or uploaded
files) into organized notes, timestamps, and action items using
speech-to-text (Whisper) + LLM summarization (Claude).
 
Run locally with:
    streamlit run app.py
"""
 
import os
import tempfile
 
import streamlit as st
from dotenv import load_dotenv
 
from utils.transcribe import download_youtube_audio, transcribe_audio
from utils.summarize import generate_notes
 
load_dotenv()
 
st.set_page_config(
    page_title="Video Note Extractor",
    page_icon="🎬",
    layout="centered",
)
 
# ---------- Sidebar ----------
with st.sidebar:
    st.header("⚙️ Settings")
    api_key_input = st.text_input(
        "Groq API Key",
        type="password",
        value=os.environ.get("GROQ_API_KEY", ""),
        help="Get a completely free key at console.groq.com/keys. "
        "Not stored anywhere - only used for this session.",
    )
    model_size = st.selectbox(
        "Whisper model size",
        ["tiny", "base", "small"],
        index=1,
        help="Larger models are more accurate but slower.",
    )
    st.markdown("---")
    st.markdown(
        "**How it works**\n\n"
        "1. Audio is extracted from your video\n"
        "2. OpenAI Whisper transcribes speech to text\n"
        "3. Claude organizes it into notes, timestamps, and action items"
    )
 
# ---------- Main UI ----------
st.title("🎬 Video Note Extractor")
st.caption(
    "Turn long videos, lectures, or meetings into organized notes, "
    "key timestamps, and clear action items."
)
 
tab_youtube, tab_upload = st.tabs(["📎 YouTube Link", "📁 Upload File"])
 
with tab_youtube:
    youtube_url = st.text_input("Paste a YouTube URL")
    youtube_go = st.button("Process YouTube Video", type="primary", key="yt_btn")
 
with tab_upload:
    uploaded_file = st.file_uploader(
        "Upload a video or audio file", type=["mp4", "mov", "mp3", "wav", "m4a"]
    )
    upload_go = st.button("Process Uploaded File", type="primary", key="upload_btn")
 
 
def run_pipeline(path: str, api_key: str, whisper_size: str):
    """Runs transcription + summarization and renders the results."""
    with st.status("Processing your video...", expanded=True) as status:
        st.write("🎧 Transcribing audio with Whisper (this can take a minute)...")
        transcript = transcribe_audio(path, model_size=whisper_size)
 
        st.write("🧠 Generating organized notes with Claude...")
        notes = generate_notes(transcript["segments"], api_key=api_key)
 
        status.update(label="Done!", state="complete", expanded=False)
 
    st.subheader(notes.get("title", "Notes"))
    if notes.get("summary"):
        st.write(notes["summary"])
 
    st.markdown("### 📝 Organized Notes")
    for item in notes.get("notes", []):
        st.markdown(f"- {item}")
 
    if notes.get("timestamps"):
        st.markdown("### ⏱️ Key Timestamps")
        for ts in notes["timestamps"]:
            st.markdown(f"**{ts.get('time', '')}** — {ts.get('label', '')}")
 
    if notes.get("action_items"):
        st.markdown("### ✅ Action Items")
        for action in notes["action_items"]:
            st.checkbox(action, key=f"action_{hash(action)}")
 
    with st.expander("📄 View full transcript"):
        st.write(transcript["text"])
 
 
if youtube_go:
    if not youtube_url:
        st.warning("Please paste a YouTube URL first.")
    elif not api_key_input:
        st.warning("Please enter your Groq API key in the sidebar.")
    else:
        try:
            with st.spinner("Downloading audio from YouTube..."):
                audio_path = download_youtube_audio(youtube_url)
            run_pipeline(audio_path, api_key_input, model_size)
        except Exception as e:
            st.error(f"Something went wrong: {e}")
 
if upload_go:
    if not uploaded_file:
        st.warning("Please upload a file first.")
    elif not api_key_input:
        st.warning("Please enter your Anthropic API key in the sidebar.")
    else:
        try:
            suffix = os.path.splitext(uploaded_file.name)[1]
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(uploaded_file.read())
                audio_path = tmp.name
            run_pipeline(audio_path, api_key_input, model_size)
        except Exception as e:
            st.error(f"Something went wrong: {e}")
 
st.markdown("---")
st.caption("Built with Streamlit")