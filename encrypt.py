import sounddevice as sd
import speech_recognition as sr
import soundfile as sf
import os
import tkinter as tk
from tkinter import messagebox
from pathlib import Path


class EncryptionApp:

    def __init__(self, master):
        self.master = master
        master.title("Voice Encryption Tool")
        master.geometry("600x500")
        master.resizable(False, False)
        master.configure(bg="#2c3e50")

        # Paths for files
        self.BASE_DIR = Path(os.getcwd()) / "temp_encryption_files"
        self.AUDIO_FILE = self.BASE_DIR / "audio_file.wav"
        self.TEXT_FILE = self.BASE_DIR / "textfile.txt"
        self.ENCRYPTED_FILE = self.BASE_DIR / "en_textfile.txt"
        self.BASE_DIR.mkdir(exist_ok=True)

        self.Fs = 44100
        self.duration = 7

        # Title Label
        self.title_label = tk.Label(
            master, text="VOICE-TO-ENCRYPT",
            bg="#34495e", fg="#ecf0f1",
            font=("Inter", 20, "bold"), pady=10
        )
        self.title_label.pack(fill=tk.X)

        # Status label
        self.status_var = tk.StringVar(value="Ready. Press START RECORDING.")
        self.status_label = tk.Label(
            master, textvariable=self.status_var,
            bg="#2c3e50", fg="#3498db",
            font=("Inter", 12)
        )
        self.status_label.pack(pady=15, fill=tk.X)

        # Buttons
        self.frame = tk.Frame(master, bg="#2c3e50")
        self.frame.pack()

        self.record_btn = self._create_button("1. Start Recording", self.recording, "#27ae60")
        self.recognize_btn = self._create_button("2. Convert to Text", self.recognise, "#f39c12", state=tk.DISABLED)
        self.encrypt_btn = self._create_button("3. Encrypt & Show", self.encrypt, "#c0392b", state=tk.DISABLED)

        # Output text box
        self.output_box = tk.Text(master, height=10, width=70, font=("Inter", 12))
        self.output_box.pack(pady=15)

    def _create_button(self, text, command, color, state=tk.NORMAL):
        btn = tk.Button(
            self.frame, text=text, command=command,
            font=("Inter", 12, "bold"),
            bg=color, fg="white",
            padx=15, pady=10, state=state
        )
        btn.pack(side=tk.LEFT, padx=10)
        return btn

    def update_status(self, message, color="#3498db"):
        self.status_var.set(message)
        self.status_label.config(fg=color)
        self.master.update()

    def recording(self):
        try:
            self.update_status(f"Recording... Speak now for {self.duration} seconds", "#e74c3c")
            audio_data = sd.rec(
                int(self.duration * self.Fs),
                samplerate=self.Fs, channels=1,
                dtype='int16', blocking=True
            )
            sf.write(str(self.AUDIO_FILE), audio_data, self.Fs)
            self.update_status(f"Recording completed! Saved as {self.AUDIO_FILE.name}", "#2ecc71")
            self.recognize_btn.config(state=tk.NORMAL)
            self.record_btn.config(state=tk.DISABLED)
        except Exception as e:
            messagebox.showerror("Recording Error", str(e))
            self.update_status("Recording failed.", "#e74c3c")

    def recognise(self):
        self.update_status("Converting speech to text...", "#f39c12")
        r = sr.Recognizer()
        try:
            with sr.AudioFile(str(self.AUDIO_FILE)) as source:
                audio = r.record(source)

            text = r.recognize_google(audio)

            with open(self.TEXT_FILE, 'w', encoding='utf-8') as f:
                f.write(text)

            # Show recognized text in GUI
            self.output_box.delete("1.0", tk.END)
            self.output_box.insert(tk.END, "Recognized (plaintext):\n" + text + "\n\n")

            self.update_status(f"Text saved as {self.TEXT_FILE.name}", "#2ecc71")
            self.recognize_btn.config(state=tk.DISABLED)
            self.encrypt_btn.config(state=tk.NORMAL)

        except sr.UnknownValueError:
            messagebox.showwarning("Recognition", "Could not understand audio.")
            with open(self.TEXT_FILE, 'w', encoding='utf-8') as f:
                f.write("ERROR: Could not understand audio.")
            self.output_box.delete("1.0", tk.END)
            self.output_box.insert(tk.END, "Recognition failed. Saved error message.\n")
            self.encrypt_btn.config(state=tk.NORMAL)
        except sr.RequestError as e:
            messagebox.showerror("Recognition Error", f"API/network error: {e}")
            with open(self.TEXT_FILE, 'w', encoding='utf-8') as f:
                f.write(f"ERROR: {e}")
            self.encrypt_btn.config(state=tk.NORMAL)
        except Exception as e:
            messagebox.showerror("Recognition Error", str(e))

    def encrypt(self):
        self.update_status("Encrypting text...", "#3498db")

        alphabet = "0123456789abcdefghijklmnopqrstuvwxyz"
        seq = [-1, 2, 0, -3, 1, -4, -2, -9]
        encrypted_data = []

        try:
            with open(self.TEXT_FILE, 'r', encoding='utf-8') as f:
                txt = f.read().lower()

            # Encrypt each character according to sequence
            for i, ch in enumerate(txt):
                if ch in alphabet:
                    idx = alphabet.index(ch)
                    shift = seq[i % len(seq)]
                    new_idx = (idx + shift) % len(alphabet)
                    encrypted_data.append(alphabet[new_idx])
                else:
                    encrypted_data.append(ch)

            encrypted_text = "".join(encrypted_data)

            # Write encrypted file
            with open(self.ENCRYPTED_FILE, 'w', encoding='utf-8') as f_out:
                f_out.write(encrypted_text)

            # Show encrypted text in GUI
            self.output_box.delete("1.0", tk.END)
            self.output_box.insert(tk.END, "Encrypted text:\n" + encrypted_text)

            self.update_status(f"Encryption complete! Saved as {self.ENCRYPTED_FILE.name}", "#2ecc71")
            self.encrypt_btn.config(state=tk.DISABLED)
            self.record_btn.config(state=tk.NORMAL)

            # ✅ All files remain in folder, nothing deleted

        except FileNotFoundError:
            messagebox.showerror("Encryption Error", "Text file not found.")
            self.update_status("Encryption failed (File Not Found).", "#e74c3c")
        except Exception as e:
            messagebox.showerror("Encryption Error", f"Unexpected error: {e}")
            self.update_status("Encryption failed.", "#e74c3c")


if __name__ == "__main__":
    root = tk.Tk()
    app = EncryptionApp(root)
    root.mainloop()
