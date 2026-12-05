from utils.audio_processor import process_input
from core.transcriber import transcribe_all

source = "https://youtu.be/vZtjF9cnhZY?si=p2PSgM7uoDsrOPas"

chunks = process_input(source)

print(transcribe_all(chunks, translate=True))