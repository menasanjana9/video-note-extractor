# 🎬 Video Note Extractor

Turn long videos — YouTube content, lectures, or meetings — into **organized notes, key timestamps, and clear action items**, powered by speech-to-text and an LLM.

**[🔗 Live Demo](#)** &nbsp;|&nbsp; Built with Python, Streamlit, OpenAI Whisper, and Anthropic Claude

---

## ✨ Features

-  **Two input modes** — paste a YouTube link, or upload a video/audio file directly
-  **Accurate transcription** — uses OpenAI's open-source Whisper model for speech-to-text
-  **AI-organized notes** — Claude structures the raw transcript into readable, topic-grouped notes
-  **Key timestamps** — automatically surfaces the most important moments in the video
-  **Action items** — extracts concrete takeaways and to-dos, ready to check off
-  **Full transcript access** — the raw transcript is always available for reference
-  **Clean, responsive UI** — built with Streamlit for a fast, no-frills user experience

##  Tech Stack

| Layer            | Technology                          |
|-------------------|--------------------------------------|
| Frontend/UI       | Streamlit                            |
| Video downloading | yt-dlp                               |
| Speech-to-text    | OpenAI Whisper (local, open-source)  |
| Summarization     | Anthropic Claude API                 |
| Language          | Python 3.10+                         |

## 🖼️ How It Works

1. User provides a YouTube link or uploads a video/audio file
2. `yt-dlp` extracts the audio track (for YouTube links)
3. Whisper transcribes the audio into text with timestamps
4. The timestamped transcript is sent to Claude, which returns structured notes, key timestamps, and action items as JSON
5. Streamlit renders the results in a clean, interactive UI

##  Running Locally

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/video-note-extractor.git
cd video-note-extractor

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your API key
cp .env.example .env
# then edit .env and paste your Anthropic API key

# 4. Run the app
streamlit run app.py
```

The app also lets you paste your API key directly into the sidebar at runtime, so a `.env` file isn't strictly required.

##  Getting an API Key

This project uses the [Anthropic API](https://console.anthropic.com/) (Claude). New accounts receive free trial credit, and this app's typical usage cost is a fraction of a cent per video.

## 📂 Project Structure

```
video-note-extractor/
├── app.py                 # Main Streamlit application
├── utils/
│   ├── transcribe.py      # YouTube download + Whisper transcription
│   └── summarize.py       # Claude-powered note generation
├── requirements.txt       # Python dependencies
├── .env.example           # Template for API key configuration
└── .streamlit/config.toml # UI theme configuration
```

## 🛣️ Possible Future Improvements

- Support for multiple languages
- Export notes as PDF or Markdown
- Speaker diarization (identify who said what in meetings)
- Retrieval-augmented Q&A over past transcripts (RAG)

## 📄 License

MIT License — free to use and modify.

---

*Built as a portfolio project exploring practical applications of speech-to-text and LLM-based summarization.*