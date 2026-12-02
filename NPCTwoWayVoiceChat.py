from tkinter import *
from tkinter.scrolledtext import ScrolledText
from tkinter import ttk
import requests
import ollama
import pyaudio
import speech_recognition as sr
import pyttsx3

messages = [
    {"role": "system", "content": "You are a helpful pirate assistant."}
]
r = sr.Recognizer()
stop_listening = None

def ask(user_text: str, direction: str = "You are a helpful assistant.") -> str:
    messages[0]["content"] = direction
    messages.append({"role": "user", "content": user_text})
    res = ollama.chat(model="llama3.2", messages=messages)
    reply = res["message"]["content"]
    messages.append({"role": "assistant", "content": reply})
    return reply

def on_submit_clicked():
    # disable the button    
    submit_button.config(state="disabled")

    # build the prompt 
    text = conversation_entry.get("1.0", "end-1c")
    direction = direction_text.get("1.0", "end-1c")

    # get response from ollama
    reply = ask(text,direction)

    # post the reply
    conversation_log_entry.configure(state="normal")
    conversation_log_entry.insert(END, reply+"\n")
    conversation_log_entry.see(END)
    conversation_log_entry.configure(state="disabled")
    conversation_entry.delete("1.0", END)

    # voice the reply
    engine = pyttsx3.init()
    engine.say(reply)
    engine.runAndWait()

    # reinable the button    
    submit_button.config(state="normal")

def audio_callback(recognizer, audio):
    # Runs in a background thread.
    try:
        text = recognizer.recognize_google(audio)
        print("You said:", text)
        conversation_entry.insert(END, text+"\n")
    except sr.UnknownValueError:
        print("Could not understand the audio")
    except sr.RequestError as error:
        print("Recognition failed:", error)

def on_press(event):
    global stop_listening
    if stop_listening is None:
        print("Listening...")
        stop_listening = r.listen_in_background(
            sr.Microphone(),
            audio_callback,
            phrase_time_limit=10,
        )

def on_release(event):
    global stop_listening

    if stop_listening is not None:
        stop_listening(wait_for_stop=False)
        stop_listening = None
        print("Stop requested")

root = Tk()
frm = ttk.Frame(root, padding=10)
frm.grid()
ttk.Label(frm, text="NPC Chat").grid(column=0, row=0, columnspan=3)
ttk.Label(frm, text="Direction").grid(column=0, row=1, columnspan=3)
direction_text = ScrolledText(frm,height=10)
direction_text.insert("1.0", "You are a helpful pirate assistant.")
direction_text.grid(column=0, row=2, columnspan=3)

ttk.Label(frm, text="Conversation log").grid(column=0, row=3, columnspan=3)
conversation_log_entry = ScrolledText(frm, height=10, state="disabled" )
conversation_log_entry.grid(column=0, row=4,columnspan=3)

ttk.Label(frm, text="Ask the NPC something.").grid(column=0, row=5, columnspan=3)
conversation_entry = ScrolledText(frm, height=3)
conversation_entry.grid(column=0, row=6, columnspan=3)
ppt_button = ttk.Button(frm, text="Push To Talk")
ppt_button.grid(column=0, row=7)
ppt_button.bind("<ButtonPress-1>", on_press)
ppt_button.bind("<ButtonRelease-1>", on_release)


submit_button = ttk.Button(frm, text="Submit", command = on_submit_clicked)
submit_button.grid(column=1, row=7)
ttk.Button(frm, text="Quit", command=root.destroy).grid(column=2, row=7)
root.mainloop()