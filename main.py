
import speech_recognition as sr
import webbrowser
import pyttsx3
import music_library
import requests
import json
import subprocess
from dotenv import load_dotenv
import os
from openai import OpenAI
import ollama
# 1. Initialize the recognizer
recognizer = sr.Recognizer()
engine = pyttsx3.init()
load_dotenv()
client = OpenAI()
news_api_key = os.getenv("NEWS_API_KEY")


def speak(text):
    if not text:
        return
    subprocess.run(["say", str(text)])
    # engine.say(text)
    # engine.runAndWait()

def ask_ai(prompt):
    response = client.responses.create(
        model="gpt-6.3-astra",
        instructions=(
            "You are Jarvis, a helpful voice assistant. "
            "Give short, clear and conversational answers. "
            "Use simple language."
        ),
        input=prompt
    )

    return response.output_text

def ask_ollama(prompt):
    response = ollama.chat(
        model="llama3.2:1b",
        messages=[
             {
                "role": "system",
                "content": "You are Jarvis, a voice assistant. Always give short, simple and direct answers in 1-3 sentences. Avoid unnecessary explanations."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return(response["message"]["content"])

    
def processCommand(c):
    if "open google" in c.lower():
        webbrowser.open("https://www.google.com/")
    elif "open youtube" in c.lower():
            webbrowser.open("https://www.youtube.com/")
    elif "open facebook" in c.lower():
            webbrowser.open("https://www.facebook.com/")
    elif "open linkedin" in c.lower():
            webbrowser.open("https://www.linkedin.com/")
    elif c.lower().startswith("play"):
        song = c.lower().removeprefix("play").strip()
        print("song =>", song)
        link = music_library.music.get(song)

        if link:
            print(link)
            webbrowser.open(link)
        else:
            print(f"'{song}' song doesn't exist.")
    elif "news" in c.lower():
        response = requests.get(f"https://newsapi.org/v2/top-headlines?country=us&apiKey={news_api_key}")
        # print(json.dumps(response.json(), indent=4, ensure_ascii=False))
        # for news_title in news_list:
        json_response = response.json()
        # print(json_response.get('status'))
        if json_response.get('status') == "ok":
            #  print(json_response.get('articles'))
            for article in json_response.get("articles", [])[:5]:
                print(article.get("title"))
                speak(article.get("title"))
        else:
            print("Error:", json_response.get("message"))
    else:
        print("Let OpenAI handle the request")

        try:
            response = ask_ollama(c)

            print("Jarvis:", response)
            speak(response)

        except Exception as e:
            print("OpenAI Error:", e)
            speak("Sorry, something went wrong.")       
         



if __name__ == "__main__":
    speak("Initilizing Jarvis")
    while True:
        # 3. Convert speech to text
        try:
            # 2. Capture audio from the microphone
            with sr.Microphone() as source:
                print("Adjusting for ambient noise... Please wait.")
                recognizer.adjust_for_ambient_noise(source, duration=1)
                
                print("Listening... Speak now!")
                audio = recognizer.listen(source)
            text = recognizer.recognize_google(audio)
            print("You said:", text.lower())
            
            # if "jarvis" in text.lower():
            speak("Hey! Whats up")
            with sr.Microphone() as source:
                print("Jarvis active now...")
                recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = recognizer.listen(source)
            command = recognizer.recognize_google(audio)
            processCommand(command)
        except sr.UnknownValueError:
            print("Sorry, I could not understand the audio.")
        except sr.RequestError as e:
            print(f"Could not request results from the service; {e}")
