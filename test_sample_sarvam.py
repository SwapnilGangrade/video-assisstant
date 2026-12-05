from dotenv import load_dotenv
load_dotenv()

from utils.audio_processor import process_input
from core.transcriber import transcribe_all


source = "https://youtu.be/vZtjF9cnhZY?si=OOp1Tm1sABiujmvq"
language = "hinglish"

chunks = process_input(source)
transcript = transcribe_all(chunks, language=language)

print("========= FULL TRANSCRIPT ================= \n")
print(transcript)