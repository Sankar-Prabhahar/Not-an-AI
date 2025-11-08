# Modules*
import speech_recognition as sr
import pyttsx3
import webbrowser
import datetime
import random
import pyautogui
import requests
from bs4 import BeautifulSoup
import json
import os
import re
import customtkinter as ctk

from duckduckgo_search import DDGS

from threading import Thread
import time


# initializing
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('rate', 150) 
recognizer = sr.Recognizer()
voices = engine.getProperty('voices')


engine.setProperty('voice', voices[0].id)  # Change index based on list




# Speak
def speak(text):
    print("Jarvis:", text)
    engine.say(text)
    engine.runAndWait()

# Listening function

def listen():
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=0.3)
        try:
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=8)
            command = recognizer.recognize_google(audio).lower()
            print("You said:", command)
            return command
        except sr.WaitTimeoutError:
            print("Timeout: No speech detected.")
            return ""
        except sr.UnknownValueError:
            print("Could not understand.")
            return ""
        except sr.RequestError:
            print("Google Speech API error.")
            return ""


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")



# Close Tab function
def close_tab():
    pyautogui.hotkey('ctrl', 'w')  
   
    speak("Closed the current tab.")
# Google**
def search_google(query):
    url = f"https://www.google.com/search?q={query}"
    speak("Searching Google for " + query)
    webbrowser.open(url)
# Advanced search
def summarize_text(text, max_sentences=2):
    sentences = text.split('. ')
    summary = '. '.join(sentences[:max_sentences])
    return summary.strip()

def search_duckduckgo(query):
    try:
        url = "https://api.duckduckgo.com/"
        params = {
            "q": query,
            "format": "json",
            "no_html": 1,
            "skip_disambig": 1
        }

        res = requests.get(url, params=params)
        data = res.json()

        answer = data.get("AbstractText") or data.get("Answer") or data.get("Definition")

        if answer:
            summarized = summarize_text(answer, max_sentences=2)
            speak(summarized)
        else:
            speak("I couldn't find a direct answer. Let me open Google for you.")
            webbrowser.open(f"https://www.google.com/search?q={query}")
    except Exception as e:
        print("Error:", e)
        speak("Sorry, something went wrong while searching.")
# Memory
memory_file = "memory.json"
def load_memory():
    if not os.path.exists(memory_file):
        return {}
    with open(memory_file, "r") as file:
        return json.load(file)

def save_memory(memory):
    with open(memory_file, "w") as file:
        json.dump(memory, file, indent=2)
def clean_key(text):
    # Remove filler words and possessives
    text = re.sub(r"\b(my|that|the|a|an|this|is|are|was|were|please|remember|your)\b", "", text)
    text = text.strip(" :.-").lower()
    return text

def extract_key_value(statement):
    statement = statement.lower().strip()
    if statement.startswith("remember"):
        statement = statement.replace("remember", "", 1).strip()

    # Try to extract using common patterns
    separators = [" is ", " equals ", " = ", ": "]
    for sep in separators:
        if sep in statement:
            parts = statement.split(sep, 1)
            key = clean_key(parts[0])
            value = parts[1].strip()
            return key, value

    return clean_key(statement), "Not specified"
def remember_from_sentence(statement):
    memory = load_memory()
    key, value = extract_key_value(statement)
    memory[key] = value
    save_memory(memory)
    return f"Got it. I’ll remember that {key} is {value}."

def list_memories():
    memory = load_memory()
    if not memory:
        return "I don't have anything remembered yet."
    result = "Here's what I remember:\n"
    for key, value in memory.items():
        result += f"🔹 {key} → {value}\n"
    return result.strip()

def delete_memory(key):
    memory = load_memory()
    key = clean_key(key)
    # Exact match
    if key in memory:
        del memory[key]
        save_memory(memory)
        return f"Deleted memory for {key}."
    # Try fuzzy match
    for k in list(memory.keys()):
        if key in k:
            del memory[k]
            save_memory(memory)
            return f"Deleted memory related to {k}."
    return "I couldn't find that memory to delete."

def clear_all_memory():
    save_memory({})
    return "All memories cleared!"
def recall_memory(query):
    memory = load_memory()
    query = clean_key(query)
    
    for key in memory:
        if query in key or key in query:
            return f"{key} is {memory[key]}."
    
    return "I couldn't find anything about that."
def get_top_result(query):
    with DDGS() as ddgs:
        results = ddgs.text(query, region='in-en', safesearch='Moderate', max_results=1)
        for result in results:
            return result.get('href')

def get_summary_from_url(url, max_sentences=2):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        res = requests.get(url, headers=headers, timeout=5)
        soup = BeautifulSoup(res.text, 'html.parser')

        # Extract all paragraphs
        paragraphs = soup.find_all('p')
        text = ' '.join(p.get_text() for p in paragraphs)
        sentences = text.split('. ')
        summary = '. '.join(sentences[:max_sentences])
        return summary.strip()
    except Exception as e:
        print("Error in scraping:", e)
        return "Sorry, I couldn’t fetch a proper summary."

def smart_search_and_speak(query):
    speak("Let me find that for you.")
    url = get_top_result(query)
    if url:
        summary = get_summary_from_url(url)
        speak(summary)
    else:
        speak("I couldn’t find anything useful.")





# Main 
def main():

    
    
    while True:
        
        command = listen()
        if "hey jarvis" in command:
            speak("Yes, how can I help?")
            

            command = listen()
        if "jarvis" in command:
            speak("Yes,How can i help you?")
        elif "exit" in command or "quit" in command:
            speak("Goodbye!")
            break
        elif "open google" in command:
            webbrowser.open("https://www.google.com/")
            speak("Opening Google!")
        elif "open youtube" in command:
            webbrowser.open("https://www.youtube.com/")
            speak("opening youtube!")
        elif "open spotify" in command:
            webbrowser.open('https://open.spotify.com/collection/tracks')
            speak("Opening spotify!")

        elif "i'm fine" in command or "i am fine" in command:
            speak("Glad to hear that!")
        elif "thank you" in command or "thanks" in command:
            speak("You're always welcome!")
        elif "good morning" in command:
            speak("Good morning! Wishing you a productive day ahead.")
        elif "good night" in command:
            speak("Good night! Sweet dreams.")
        elif "what time" in command or "tell me time" in command:
            now = datetime.datetime.now()
            current_time = now.strftime("%I:%M %p")
            speak(f"The current time is {current_time}")
        elif "open" in command:
            wb = command.replace("open","")
            webbrowser.open(f"{wb}.com")
            speak(f"opening{wb}")
        
        elif "search" in command or "who is" in command or "what is" in command:
            query = command.replace("search", "").replace("jarvis", "").strip()
            smart_search_and_speak(query)
            query = command.replace("search for", "").replace("google", "").replace("tell me about", "").strip()
            search_duckduckgo(query)
        elif "what is" in command or "do you remember" in command or "tell me" in command:
            response = recall_memory(command)
            speak(response)



        elif "close tab" in command:
          close_tab()
        elif "open new tab for" in command:
           search_term = command.replace("open new tab for", "").strip()
           url = f"https://www.google.com/search?q={search_term}"
           webbrowser.open_new_tab(url)
           speak(f"Searching Google for {search_term}")
                # Remember something
        elif command.startswith("remember"):
            reply = remember_from_sentence(command)
            speak(reply)

        elif "memory list" in command or "what do you remember" in command:
            speak(list_memories())

        elif "delete memory for" in command:
            key = command.replace("delete memory for", "").strip()
            speak(delete_memory(key))

        elif "clear all memory" in command:
            speak(clear_all_memory())





 
if __name__ == "__main__":

        main()
