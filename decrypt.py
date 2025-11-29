import os
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

class DecryptionApp:
    def __init__(self, master):
        self.master = master
        master.title("Decryption Tool")
        master.geometry("600x400")
        master.configure(bg="#2c3e50")
        master.resizable(False, False)

        # Path to the encrypted file
        self.BASE_DIR = Path(os.getcwd()) / "temp_encryption_files"
        self.ENCRYPTED_FILE = self.BASE_DIR / "en_textfile.txt"

        # Title label
        self.title_label = tk.Label(
            master,
            text="DECRYPT VOICE TEXT",
            bg="#34495e",
            fg="#ecf0f1",
            font=("Inter", 20, "bold"),
            pady=10
        )
        self.title_label.pack(fill=tk.X)

        # Status label
        self.status_var = tk.StringVar(value="Ready. Press DECRYPT to start.")
        self.status_label = tk.Label(
            master,
            textvariable=self.status_var,
            bg="#2c3e50",
            fg="#3498db",
            font=("Inter", 12)
        )
        self.status_label.pack(pady=15, fill=tk.X)

        # Decrypt button
        self.decrypt_btn = tk.Button(
            master,
            text="DECRYPT",
            font=("Inter", 14, "bold"),
            bg="#27ae60",
            fg="white",
            padx=15,
            pady=10,
            command=self.decrypt
        )
        self.decrypt_btn.pack(pady=10)

        # Output text box
        self.output_box = tk.Text(master, height=12, width=70, font=("Inter", 12))
        self.output_box.pack(pady=15)

    def decrypt(self):
        alphabet = "0123456789abcdefghijklmnopqrstuvwxyz"
        seq = [-1, 2, 0, -3, 1, -4, -2, -9]  # same sequence used in encryption
        decrypted_data = []

        if not self.ENCRYPTED_FILE.exists():
            messagebox.showerror("Error", f"Encrypted file not found:\n{self.ENCRYPTED_FILE}")
            self.status_var.set("Encrypted file not found.")
            return

        try:
            with open(self.ENCRYPTED_FILE, 'r', encoding='utf-8') as f:
                encrypted_text = f.read()

            # Decrypt each character
            for i, ch in enumerate(encrypted_text):
                if ch in alphabet:
                    idx = alphabet.index(ch)
                    shift = seq[i % len(seq)]
                    new_idx = (idx - shift) % len(alphabet)  # reverse shift
                    decrypted_data.append(alphabet[new_idx])
                else:
                    decrypted_data.append(ch)

            decrypted_text = "".join(decrypted_data)

            # Show decrypted text in GUI
            self.output_box.delete("1.0", tk.END)
            self.output_box.insert(tk.END, decrypted_text)

            self.status_var.set("Decryption complete!")
            messagebox.showinfo("Success", "Decryption finished successfully!")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to decrypt: {e}")
            self.status_var.set("Decryption failed.")

if __name__ == "__main__":
    root = tk.Tk()
    app = DecryptionApp(root)
    root.mainloop()
