import yt_dlp
from pydub import AudioSegment
import os
from rich import print
from pathlib import Path

DOWNLOAD_DIR = Path("downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)

# Change this to wherever your FFmpeg bin folder is located.
FFMPEG_DIR = r"C:\Users\swapnil\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg.Shared_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.1-full_build-shared\bin"

os.makedirs(DOWNLOAD_DIR, exist_ok=True)

def download_youtube_audio(url: str) -> str:
    output_template = str(DOWNLOAD_DIR / "%(title)s.%(ext)s")

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": output_template,

        # Tell yt-dlp where ffmpeg.exe and ffprobe.exe are.
        "ffmpeg_location": FFMPEG_DIR,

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

            # yt-dlp's final filename after FFmpeg conversion
            filename = ydl.prepare_filename(info)
            filename = os.path.splitext(filename)[0] + ".wav"

            return filename

    except yt_dlp.utils.DownloadError as e:
        raise RuntimeError(f"YouTube download failed: {e}") from e


url = "https://youtu.be/E6lvgbayD04?si=OWBB-bv6xge_CmPg"
url_longer = "https://youtu.be/66fblVucy2A?si=NrJ2Hix6mVwq6xhZ"

# try:
#     audio_file = download_youtube_audio(url)
#     print(f"[green]Audio saved:[/green] {audio_file}")
# except Exception as e:
#     print(f"[red]Error:[/red] {e}")


def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    output_path = os.path.splitext(input_path)[0] + "_converted.wav"
    audio = AudioSegment.from_file(input_path)
    audio = audio.set_channels(1).set_frame_rate(16000) 
    #16khz is the sweet-spot for whispr ai, set_channels means left/right earbuds me separately aane wali audio ko ek hi single channel me merge kar dena. Then if you listen this kinda audio, it will sound the same in both ears.
    audio.export(output_path, format="wav")
    return output_path


# need to chunk videos into smaller segments cus they might be of larger sizes/lengths like lecture videos
# chunk_minutes has a default value if the user isn't able to provide their own lengths, i.e. 10 mins
def chunk_audio(wav_path : str , chunk_minutes : int = 10) -> list:
    audio = AudioSegment.from_wav(wav_path)
    chunk_ms = chunk_minutes * 60 * 1000 
    #chunking works in milliseconds

    chunks = []
    #yehi output lunga mai

    for i, start in enumerate(range(0,len(audio),chunk_ms)):
        chunk = audio[start : start + chunk_ms]
        chunk_path = f"{wav_path}_chunk_{i}.wav"
        chunk.export(chunk_path , format = "wav")

        chunks.append(chunk_path)

    # this returned list will have the paths of all the chunks of a long video
    # whispr ai will process these chunks
    return chunks



#this function calls these function khud se hi, we have just have to give input to it.
def process_input(source: str) -> list:
    if source.startswith("http://") or source.startswith("https://"):
        print("Detected YouTube URL. Downloading audio...")
        wav_path = download_youtube_audio(source)
    else:
        print("Detected local file. Converting to WAV...")
        wav_path = convert_to_wav(source)

    print("Chunking audio...")
    chunks = chunk_audio(wav_path)
    print(f"Audio ready — {len(chunks)} chunk(s) created.")
    return chunks