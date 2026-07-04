"""
transcribe.py
--------------
Handles turning a video/audio source into text with timestamps.
 
Two entry points:
  - download_youtube_audio(url)  -> downloads audio from a YouTube link
  - transcribe_audio(file_path)  -> runs Whisper speech-to-text on an audio file
 
Whisper is an open-source speech recognition model from OpenAI.
It runs locally on your machine/server - no API key or cost required.
"""
 
import os
import tempfile
import whisper
import yt_dlp
 
 
def download_youtube_audio(youtube_url: str) -> str:
    """
    Downloads the audio track from a YouTube video and saves it as an mp3.
 
    Args:
        youtube_url: Full YouTube video URL.
 
    Returns:
        Path to the downloaded audio file on disk.
    """
    output_dir = tempfile.mkdtemp()
    output_template = os.path.join(output_dir, "audio.%(ext)s")
 
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
        "quiet": True,
        "noplaylist": True,
    }
 
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([youtube_url])
 
    audio_path = os.path.join(output_dir, "audio.mp3")
    return audio_path
 
 
# Whisper model is loaded once and reused across calls (loading it is slow).
_model_cache = {}
 
 
def _get_whisper_model(model_size: str = "base"):
    """
    Loads (and caches) a Whisper model.
 
    Model size options, smallest/fastest to largest/most accurate:
      tiny, base, small, medium, large
    "base" is a good balance of speed and accuracy for demos.
    """
    if model_size not in _model_cache:
        _model_cache[model_size] = whisper.load_model(model_size)
    return _model_cache[model_size]
 
 
def transcribe_audio(audio_path: str, model_size: str = "base") -> dict:
    """
    Runs speech-to-text on an audio file and returns segments with timestamps.
 
    Args:
        audio_path: Path to an audio or video file on disk.
        model_size: Which Whisper model to use (see _get_whisper_model).
 
    Returns:
        A dict with:
          - "text": the full transcript as one string
          - "segments": a list of {start, end, text} chunks with timestamps
    """
    model = _get_whisper_model(model_size)
    result = model.transcribe(audio_path, fp16=False)
 
    segments = [
        {
            "start": round(seg["start"], 1),
            "end": round(seg["end"], 1),
            "text": seg["text"].strip(),
        }
        for seg in result["segments"]
    ]
 
    return {
        "text": result["text"].strip(),
        "segments": segments,
    }
 
 
def format_timestamp(seconds: float) -> str:
    """Converts seconds (e.g. 125.4) into a readable MM:SS or HH:MM:SS string."""
    seconds = int(seconds)
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"