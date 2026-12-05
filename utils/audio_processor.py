import os
import shutil
from pathlib import Path

import yt_dlp
from pydub import AudioSegment
from rich import print


# -------------------------------------------------------------------
# Configuration
# -------------------------------------------------------------------

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


def get_ffmpeg_path() -> str:
    """
    Find FFmpeg from the system PATH.

    Locally:
        FFmpeg can be installed on Windows and added to PATH.

    Streamlit Cloud:
        FFmpeg will be installed through packages.txt and available
        automatically in PATH.
    """
    ffmpeg_path = shutil.which("ffmpeg")

    if not ffmpeg_path:
        raise RuntimeError(
            "FFmpeg was not found. "
            "Install FFmpeg and make sure it is available in PATH."
        )

    return ffmpeg_path


# -------------------------------------------------------------------
# YouTube audio
# -------------------------------------------------------------------

def download_youtube_audio(url: str) -> str:
    """
    Download audio from a YouTube URL and convert it to WAV.
    """

    ffmpeg_path = get_ffmpeg_path()

    output_template = str(DOWNLOAD_DIR / "%(title)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,

        # FFmpeg executable available through PATH.
        "ffmpeg_location": ffmpeg_path,

        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
            }
        ],

        "quiet": False,
        "noplaylist": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)

            # yt-dlp's filename before FFmpeg conversion.
            filename = ydl.prepare_filename(info)

            # FFmpegExtractAudio changes the extension to .wav.
            filename = os.path.splitext(filename)[0] + ".wav"

            if not os.path.exists(filename):
                raise RuntimeError(
                    f"Audio conversion completed, but WAV file was not found: {filename}"
                )

            return filename

    except yt_dlp.utils.DownloadError as e:
        raise RuntimeError(f"YouTube download failed: {e}") from e


# -------------------------------------------------------------------
# Local file conversion
# -------------------------------------------------------------------

def convert_to_wav(input_path: str) -> str:
    """
    Convert an audio/video file to mono 16 kHz WAV.

    16 kHz is suitable for speech recognition.
    Mono ensures the same audio is available in a single channel.
    """

    get_ffmpeg_path()

    output_path = os.path.splitext(input_path)[0] + "_converted.wav"

    audio = AudioSegment.from_file(input_path)

    audio = (
        audio
        .set_channels(1)
        .set_frame_rate(16000)
    )

    audio.export(output_path, format="wav")

    return output_path


# -------------------------------------------------------------------
# Audio chunking
# -------------------------------------------------------------------

def chunk_audio(wav_path: str, chunk_minutes: int = 10) -> list[str]:
    """
    Split a WAV file into smaller chunks.

    Default:
        10-minute chunks.

    Returns:
        List of paths to generated WAV chunks.
    """

    audio = AudioSegment.from_wav(wav_path)

    chunk_ms = chunk_minutes * 60 * 1000

    chunks = []

    for i, start in enumerate(range(0, len(audio), chunk_ms)):
        chunk = audio[start:start + chunk_ms]

        chunk_path = f"{wav_path}_chunk_{i}.wav"

        chunk.export(chunk_path, format="wav")

        chunks.append(chunk_path)

    return chunks


# -------------------------------------------------------------------
# Main input processing
# -------------------------------------------------------------------

def process_input(source: str, chunk_minutes: int = 10) -> list[str]:
    """
    Process either a YouTube URL or a local audio/video file.

    YouTube URL:
        Download → WAV → chunks

    Local file:
        Convert → WAV → chunks
    """

    if source.startswith(("http://", "https://")):
        print("Detected YouTube URL. Downloading audio...")
        wav_path = download_youtube_audio(source)

    else:
        print("Detected local file. Converting to WAV...")
        wav_path = convert_to_wav(source)

    print("Chunking audio...")

    chunks = chunk_audio(
        wav_path,
        chunk_minutes=chunk_minutes
    )

    print(f"Audio ready — {len(chunks)} chunk(s) created.")

    return chunks
