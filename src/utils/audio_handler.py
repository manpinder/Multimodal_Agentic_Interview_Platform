import io
import os
from dotenv import load_dotenv
from openai import OpenAI
load_dotenv("keys.env")

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def text_to_speech(text):
    response = client.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=text
    )
    return response.content

def transcribe_audio(audio_bytes):
    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = "recording.wav"
    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file
    )
    return transcript.text
