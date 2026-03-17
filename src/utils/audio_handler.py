import io
from openai import OpenAI
from core.api_key import openai_api

openai_client = OpenAI(api_key=openai_api)

def text_to_speech(text):
    response = openai_client.audio.speech.create(
        model="tts-1",
        voice="alloy",
        input=text
    )
    return response.content

def transcribe_audio(audio_bytes):
    if not audio_bytes or len(audio_bytes) < 3000:
        return ""
    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = "recording.wav"
    transcript = openai_client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file
    )
    return transcript.text
