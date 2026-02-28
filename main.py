import queue
import sounddevice as sd
from vosk import Model, KaldiRecognizer
import pyttsx3
import json
import datetime
import sys

WAKE_WORD = 'Hello Assistant'
model=Model("model")
recognizer=KaldiRecognizer(model,16000)
audio_queue=queue.Queue()
tts_engine=pyttsx3.init()

assistant_active = False
def callback(indata, frames, time, status):
    if status:
        print(status, file=sys.stderr)
    audio_queue.put(bytes(indata))

def classify_incent(text):
    text = text.lower()

    incent_map={
        "OPENING_HOURS": ["what are your opening hours", "when do you open", "when do you close"],
        "AVAILABLE_BOOKS": ["what books do you have", "what's in your collection", "do you have any books"],
        "EXPECTED_BOOKS": ["do you have any new books coming in", "what new books are expected", "are there any upcoming releases"],
        "LOCATION": ["where are you located", "what's your address", "how can I locate you"]
    }

    for intent, keywords in incent_map.items():
        for keyword in keywords:
            if keyword in text:
                return intent
            
    return "NOT_FOUND"

def hundle_intent(intent):
    if intent=="AVAILABLE_BOOKS":
        now=()
        return "We have a wide range of books including fiction, non-fiction, science, history, and more. Is there a specific genre you're interested in?"
    elif intent=="OPENING_HOURS":
        return "Our opening hours are from 9 AM to 6 PM, Monday to Saturday. We are closed on Sundays."
    elif intent=="EXPECTED_BOOKS":
        return "We have several exciting new books coming in soon, including the latest releases from popular authors and some highly anticipated titles. If you have any specific genres or authors in mind, I can provide more details on those."
    elif intent=="LOCATION":
        return "We are located at 123 Main Street, Anytown. You can find us in the downtown area, near the central park. If you need directions, I can help with that too!"
    elif intent=="NOT_FOUND":
        return "I'm sorry, I didn't understand that. Could you please rephrase your question or ask about something else?"
    elif intent=="EXIT":
        return "Goodbye! If you have any more questions, feel free to ask."

with sd.RawInputStream(samplerate=16000, blocksize=8000, dtype='int16', channels=1, callback=callback):

    print("Listening for wake word.....")

    while True:
        data=audio_queue.get()
        if recognizer.AcceptWaveform(data):
            result=json.loads(recognizer.Result())
            text=result.get("text","")
            
            if not text:
                continue
            print(f"Heard: {text}")

            if not assistant_active:
                if WAKE_WORD.lower() in text.lower():
                    assistant_active=True
                    tts_engine.say("How can I assist you?")
                    tts_engine.runAndWait()
                    print("Activated.......")
                continue
            intent=classify_incent(text)
            response=hundle_intent(intent)

            print("Intent:", intent)
            response=hundle_intent(intent)

            print("Intent:", intent)
            print("Response:", response)
            tts_engine.say(response)
            tts_engine.runAndWait()
            if intent == "EXIT":
                sys.exit()
            assistant_active = False
            print("Deactivated...")