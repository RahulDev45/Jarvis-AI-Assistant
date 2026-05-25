import speech_recognition as sr
import webbrowser
import pyttsx3
from musicLibrary import music
import google.generativeai as genai
import requests
from dotenv import load_dotenv
import os

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY")

genai.configure(api_key=GEMINI_API_KEY)
MODEL_NAME = "models/gemini-2.5-flash"

recognizer = sr.Recognizer()

# Function to speak
def speak(text):
    engine = pyttsx3.init()
    print(f"Jarvis: {text}")
    engine.say(text)
    engine.runAndWait()
    engine.stop()

# Function to get weather info
def get_weather(city):
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
        response = requests.get(url)
        data = response.json()

        if data["cod"] != 200:
            return "Sorry, I couldn't find the weather for that city."

        weather = data["weather"][0]["description"].capitalize()
        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]

        return f"The weather in {city} is currently {weather} with a temperature of {temp}°C, feels like {feels_like}°C, and humidity at {humidity}%."
    except Exception as e:
        return f"Sorry, I couldn’t fetch the weather data right now. {e}"

# Function to call Gemini AI
def aiProcess(command):
    try:
        print(f"Sending to Gemini: {command}")
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content(command)

        # Gemini returns response.text
        if hasattr(response, "text"):
            return response.text
        else:
            return "Sorry, I didn’t get a clear response from Gemini."
    except Exception as e:
        print(f"AI Error: {e}")
        return f"Sorry, there was an error: {e}"
    
# Function to process commands
def processCommand(c):
    if "open google" in c.lower():
        webbrowser.open("https://google.com") 
    elif "open facebook" in c.lower():
        webbrowser.open("https://facebook.com") 
    elif "open youtube" in c.lower():
        webbrowser.open("https://youtube.com") 
    elif "open linkedin" in c.lower():
        webbrowser.open("https://linkedin.com")
    elif "play" in c.lower():
        song = c.lower().replace("play", "").strip()
        if song in music:
            webbrowser.open(music[song])
        else:
            speak("Sorry, I couldn't find that song.")
    # elif "news" in c.lower(): 
    elif "weather" in c:
        # Extract city name from user command
        city = c.replace("what's the weather in", "").replace("tell me the weather in", "").replace("weather in", "").strip()
        if city == "":
            speak("Please tell me the city name.")
        else:
            weather_info = get_weather(city)
            speak(weather_info)

    else:
        output = aiProcess(c)
        speak(output)

# Main loop
if __name__=="__main__":
    speak("Initializing Jarvis ....")
    while True:
        # listen for the wake word "Jarvis"
        # obtain audio from the microphone
        
        print("recognizing...")
        try:
            with sr.Microphone() as source:
                print("Listening....")
                recognizer.energy_threshold = 300
                recognizer.dynamic_energy_threshold = False
                try:
                    recognizer.adjust_for_ambient_noise(source, duration=0.5)
                except:
                    print("Skipping noise calibration...")
                audio = recognizer.listen(source,timeout =2,phrase_time_limit=3)
                word = recognizer.recognize_google(audio)
                if "jarvis" in word.lower():
                    speak("Yes Sir")
                    with sr.Microphone() as source2:
                        print("Listening for your command...")
                        recognizer.adjust_for_ambient_noise(source2, duration=1)
                        audio2 = recognizer.listen(source2, timeout=3, phrase_time_limit=5)
                        command = recognizer.recognize_google(audio2)
                        print(f"Command: {command}")
                        processCommand(command)
                    
        except sr.WaitTimeoutError:
            print("Listening timed out, please speak louder or check your mic.")
            
        except Exception as e:
            print(f"Error:{e}")
