from tkinter import *
from tkinter import ttk
from deep_translator import GoogleTranslator
import speech_recognition as sr
import pyttsx3
import threading

# =========================
# WINDOW
# =========================

root = Tk()
root.title("Smart AI Translator")
root.geometry("860x700")
root.configure(bg="#11121A")
root.resizable(False, False)

# =========================
# VOICE ENGINES
# =========================

engine = pyttsx3.init()
recognizer = sr.Recognizer()

# =========================
# LANGUAGES
# =========================

languages = GoogleTranslator().get_supported_languages(as_dict=True)
language_names = [lang.title() for lang in languages.keys()]

# =========================
# TITLE
# =========================

title_label = Label(
    root,
    text="🌐  Smart AI Translator",
    font=("Segoe UI", 26, "bold"),
    bg="#11121A",
    fg="white"
)
title_label.pack(pady=(24, 4))

subtitle = Label(
    root,
    text="Translate · Speak · Listen",
    font=("Segoe UI", 11),
    bg="#11121A",
    fg="#6B6B8A"
)
subtitle.pack(pady=(0, 14))

# =========================
# LANGUAGE SELECT
# =========================

lang_frame = Frame(root, bg="#11121A")
lang_frame.pack(pady=6)

Label(lang_frame, text="From",
      font=("Segoe UI", 11),
      bg="#11121A",
      fg="#AAAACC").grid(row=0, column=0, padx=10)

from_lang = ttk.Combobox(lang_frame,
                          values=language_names,
                          width=22,
                          state="readonly",
                          font=("Segoe UI", 11))
from_lang.grid(row=0, column=1, padx=10)
from_lang.set("English")

def swap_languages():
    a = from_lang.get()
    b = to_lang.get()
    from_lang.set(b)
    to_lang.set(a)

swap_btn = Button(lang_frame,
                  text="⇄",
                  font=("Segoe UI", 14, "bold"),
                  bg="#2C2D3E",
                  fg="#6C63FF",
                  relief=FLAT,
                  bd=0,
                  padx=12,
                  pady=4,
                  cursor="hand2",
                  activebackground="#3A3A55",
                  activeforeground="#8B83FF",
                  command=swap_languages)
swap_btn.grid(row=0, column=2, padx=14)

Label(lang_frame, text="To",
      font=("Segoe UI", 11),
      bg="#11121A",
      fg="#AAAACC").grid(row=0, column=3, padx=10)

to_lang = ttk.Combobox(lang_frame,
                        values=language_names,
                        width=22,
                        state="readonly",
                        font=("Segoe UI", 11))
to_lang.grid(row=0, column=4, padx=10)
to_lang.set("Nepali")

# Combobox dark style
style = ttk.Style()
style.theme_use("clam")
style.configure("TCombobox",
                fieldbackground="#1C1D2B",
                background="#1C1D2B",
                foreground="white",
                selectbackground="#1C1D2B",
                selectforeground="white",
                bordercolor="#2C2D3E",
                arrowcolor="#6C63FF")
style.map("TCombobox",
          fieldbackground=[("readonly", "#1C1D2B")],
          foreground=[("readonly", "white")])

# =========================
# STATUS BAR
# =========================

status_var = StringVar(value="")
status_bar = Label(root,
                   textvariable=status_var,
                   font=("Segoe UI", 10),
                   bg="#11121A",
                   fg="#6C63FF")
status_bar.pack(pady=(6, 0))

def set_status(msg, color="#6C63FF", clear_after=3000):
    status_var.set(msg)
    status_bar.config(fg=color)
    if clear_after:
        root.after(clear_after, lambda: status_var.set(""))

# =========================
# INPUT SECTION
# =========================

Label(root,
      text="Source Text",
      font=("Segoe UI", 12, "bold"),
      bg="#11121A",
      fg="white").pack(anchor="w", padx=50, pady=(8, 2))

input_frame = Frame(root, bg="#1C1D2B",
                    highlightbackground="#3A3A55",
                    highlightthickness=1)
input_frame.pack(padx=50, fill=X)

input_text = Text(input_frame,
                  height=8,
                  font=("Segoe UI", 12),
                  bg="#1C1D2B",
                  fg="white",
                  insertbackground="white",
                  relief=FLAT,
                  bd=0,
                  padx=14,
                  pady=12,
                  wrap=WORD)
input_text.pack(fill=X)

char_var = StringVar(value="0 / 5000")
char_label = Label(root,
                   textvariable=char_var,
                   font=("Segoe UI", 9),
                   bg="#11121A",
                   fg="#44445A")
char_label.pack(anchor="e", padx=52)

def update_char(event=None):
    n = len(input_text.get("1.0", END).strip())
    char_var.set(f"{n} / 5000")
    char_label.config(fg="#EA4335" if n > 5000 else "#44445A")

input_text.bind("<KeyRelease>", update_char)

# =========================
# TRANSLATE  (threaded)
# =========================

def translate_text():
    text = input_text.get("1.0", END).strip()
    if not text:
        return
    if len(text) > 5000:
        set_status("⚠  Text exceeds 5000 characters.", "#EA4335")
        return

    translate_btn.config(state=DISABLED, text="Translating…")
    output_text.config(state=NORMAL)
    output_text.delete("1.0", END)
    output_text.insert(END, "Translating…")
    output_text.config(state=DISABLED)
    set_status("⟳  Translating…", "#6C63FF", clear_after=0)

    def do():
        try:
            src  = languages[from_lang.get().lower()]
            dest = languages[to_lang.get().lower()]
            result = GoogleTranslator(source=src, target=dest).translate(text)
            root.after(0, lambda: _show_result(result))
        except Exception as e:
            root.after(0, lambda: _show_result(None, str(e)))

    threading.Thread(target=do, daemon=True).start()

def _show_result(result, error=None):
    output_text.config(state=NORMAL)
    output_text.delete("1.0", END)
    if result:
        output_text.insert(END, result)
        set_status("✓  Translation complete.", "#34A853")
    else:
        output_text.insert(END, "Translation failed. Check your internet connection.")
        set_status("✗  " + (error or "Error."), "#EA4335")
    output_text.config(state=DISABLED)
    translate_btn.config(state=NORMAL, text="Translate")

# =========================
# VOICE INPUT  (threaded)
# =========================

def voice_input():
    mic_btn.config(state=DISABLED)
    set_status("🎤  Adjusting for ambient noise…", "#6C63FF", clear_after=0)

    def listen():
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.8)
                root.after(0, lambda: set_status("🎤  Listening… Speak now!", "#A78BFA", clear_after=0))
                audio = recognizer.listen(source, timeout=8, phrase_time_limit=15)

            root.after(0, lambda: set_status("⟳  Recognising speech…", "#6C63FF", clear_after=0))
            lang_code = languages.get(from_lang.get().lower(), "en-US")
            text = recognizer.recognize_google(audio, language=lang_code)
            root.after(0, lambda: _insert_voice(text))

        except sr.WaitTimeoutError:
            root.after(0, lambda: set_status("⚠  No speech detected. Try again.", "#EA4335"))
        except sr.UnknownValueError:
            root.after(0, lambda: set_status("⚠  Could not understand. Speak clearly.", "#EA4335"))
        except sr.RequestError:
            root.after(0, lambda: set_status("✗  Speech service unavailable.", "#EA4335"))
        except Exception as e:
            root.after(0, lambda: set_status(f"✗  {e}", "#EA4335"))
        finally:
            root.after(0, lambda: mic_btn.config(state=NORMAL))

    threading.Thread(target=listen, daemon=True).start()

def _insert_voice(text):
    input_text.delete("1.0", END)
    input_text.insert(END, text)
    update_char()
    set_status("✓  Voice captured!", "#34A853", clear_after=1500)
    root.after(400, translate_text)

# =========================
# SPEAK SOURCE  (threaded)
# =========================

def speak_input():
    text = input_text.get("1.0", END).strip()
    if not text:
        set_status("⚠  Source box is empty.", "#EA4335")
        return
    speak_in_btn.config(state=DISABLED)
    set_status("🔊  Reading source text…", "#6C63FF", clear_after=0)

    def say():
        try:
            engine.say(text)
            engine.runAndWait()
            root.after(0, lambda: set_status("✓  Done.", "#34A853"))
        except Exception as e:
            root.after(0, lambda: set_status(f"✗  TTS error: {e}", "#EA4335"))
        finally:
            root.after(0, lambda: speak_in_btn.config(state=NORMAL))

    threading.Thread(target=say, daemon=True).start()

# =========================
# SPEAK OUTPUT  (threaded)
# =========================

def speak_output():
    text = output_text.get("1.0", END).strip()
    if not text:
        set_status("⚠  Nothing to listen to. Translate first.", "#EA4335")
        return
    listen_btn.config(state=DISABLED)
    set_status("🔊  Speaking translation…", "#6C63FF", clear_after=0)

    def say():
        try:
            engine.say(text)
            engine.runAndWait()
            root.after(0, lambda: set_status("✓  Done.", "#34A853"))
        except Exception as e:
            root.after(0, lambda: set_status(f"✗  TTS error: {e}", "#EA4335"))
        finally:
            root.after(0, lambda: listen_btn.config(state=NORMAL))

    threading.Thread(target=say, daemon=True).start()

# =========================
# COPY OUTPUT
# =========================

def copy_text():
    text = output_text.get("1.0", END).strip()
    if not text:
        set_status("⚠  Nothing to copy.", "#EA4335")
        return
    root.clipboard_clear()
    root.clipboard_append(text)
    set_status("✓  Copied to clipboard.", "#34A853")

# =========================
# CLEAR ALL
# =========================

def clear_text():
    input_text.delete("1.0", END)
    output_text.config(state=NORMAL)
    output_text.delete("1.0", END)
    output_text.config(state=DISABLED)
    update_char()
    status_var.set("")

# =========================
# KEYBOARD SHORTCUT
# =========================

def handle_enter(event):
    if event.state & 0x0001:   # Shift+Enter → new line
        return
    translate_text()
    return "break"

input_text.bind("<Return>", handle_enter)

# =========================
# BUTTONS
# =========================

btn_frame = Frame(root, bg="#11121A")
btn_frame.pack(pady=14)

def _btn(parent, text, bg, fg, cmd, col, bold=False):
    b = Button(parent,
               text=text,
               font=("Segoe UI", 11, "bold" if bold else "normal"),
               bg=bg, fg=fg,
               relief=FLAT, bd=0,
               padx=18, pady=8,
               cursor="hand2",
               activebackground=bg,
               activeforeground=fg,
               command=cmd)
    b.grid(row=0, column=col, padx=7)
    return b

translate_btn = _btn(btn_frame, "Translate",  "#6C63FF", "white",   translate_text, 0, bold=True)
mic_btn       = _btn(btn_frame, "🎤 Speak",   "#2C2D3E", "white",   voice_input,    1)
speak_in_btn  = _btn(btn_frame, "🔊 Read",    "#2C2D3E", "white",   speak_input,    2)
listen_btn    = _btn(btn_frame, "🔊 Listen",  "#2C2D3E", "#A78BFA", speak_output,   3)
copy_btn      = _btn(btn_frame, "📋 Copy",    "#2C2D3E", "white",   copy_text,      4)
clear_btn     = _btn(btn_frame, "✕ Clear",    "#2C2D3E", "#FF6B6B", clear_text,     5)

# Hover tooltips via status bar
TIPS = {
    translate_btn: "Translate text  (Enter)",
    mic_btn:       "Record voice → auto-translate",
    speak_in_btn:  "Read source text aloud",
    listen_btn:    "Read translated text aloud",
    copy_btn:      "Copy translation to clipboard",
    clear_btn:     "Clear all text",
}
for btn, tip in TIPS.items():
    btn.bind("<Enter>", lambda e, t=tip: set_status(t, "#44446A", clear_after=0))
    btn.bind("<Leave>", lambda e: status_var.set(""))

# =========================
# OUTPUT SECTION
# =========================

Label(root,
      text="Translated Text",
      font=("Segoe UI", 12, "bold"),
      bg="#11121A",
      fg="white").pack(anchor="w", padx=50, pady=(4, 2))

output_frame = Frame(root, bg="#1C1D2B",
                     highlightbackground="#3A3A55",
                     highlightthickness=1)
output_frame.pack(padx=50, fill=X)

output_text = Text(output_frame,
                   height=9,
                   font=("Segoe UI", 12),
                   bg="#1C1D2B",
                   fg="#A78BFA",
                   relief=FLAT,
                   bd=0,
                   padx=14,
                   pady=12,
                   wrap=WORD,
                   state=DISABLED)
output_text.pack(fill=X)

# =========================
# FOOTER
# =========================

Label(root,
      text="Enter = translate  ·  Shift+Enter = new line  ·  Made with ♥ in Python",
      font=("Segoe UI", 9),
      bg="#11121A",
      fg="#2C2D3E").pack(pady=(10, 6))

# =========================
# LAUNCH
# =========================

input_text.focus()
root.mainloop()