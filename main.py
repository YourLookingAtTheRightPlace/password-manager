from tkinter import messagebox
import secrets
import string
import json
import os
from cryptography.fernet import Fernet, InvalidToken
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KEY_PATH = os.path.join(BASE_DIR, "key.env")

if os.path.exists(KEY_PATH):
    with open(KEY_PATH, "rb") as file:
        key = file.read()
else:
    key = Fernet.generate_key()
    with open(KEY_PATH, "wb") as file:
        file.write(key)

f = Fernet(key)

# ── App Window ──────────────────────────────────────
window = ctk.CTk()
window.title("Password Manager")
window.geometry("600x700")
window.resizable(False, False)

FONT = ("Courier", 13, "bold")
LABEL_FONT = ("Courier", 12)

# ── Helper: load vault ───────────────────────────────
def load_vault():
    try:
        with open(os.path.join(BASE_DIR, "password.json"), "rb") as r:
            decrypted = f.decrypt(r.read())
            return json.loads(decrypted)
    except FileNotFoundError:
        return {}
    except (json.JSONDecodeError, InvalidToken):
        return {}

# ── Helper: save vault ───────────────────────────────
def save_vault(data):
    with open(os.path.join(BASE_DIR, "password.json"), "wb") as w:
        w.write(f.encrypt(json.dumps(data).encode()))

# ── Password generator ───────────────────────────────
def gps(length=16):
    alphabet = string.hexdigits
    return "".join(secrets.choice(alphabet) for _ in range(length))

def generate_and_show():
    password_input.delete(0, "end")
    password_input.insert(0, gps(16))

# ── Search ───────────────────────────────────────────
def search():
    query = search_input.get().strip().lower()
    for widget in results_frame.winfo_children():
        widget.destroy()

    if not query:
        pass

    data = load_vault()
    matches = {k: v for k, v in data.items() if query in k.lower()}

    if not matches:
        ctk.CTkLabel(results_frame, text="No results found.", font=LABEL_FONT).pack(pady=10)
        return

    for site, creds in matches.items():
        card = ctk.CTkFrame(results_frame, corner_radius=8)
        card.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(card, text=site, font=("Courier", 13, "bold"), anchor="w").grid(row=0, column=0, padx=12, pady=(8, 2), sticky="w")
        ctk.CTkLabel(card, text=creds["Username/Email"], font=LABEL_FONT, anchor="w", text_color="gray").grid(row=1, column=0, padx=12, sticky="w")
        ctk.CTkLabel(card, text=creds["Password"], font=LABEL_FONT, anchor="w").grid(row=2, column=0, padx=12, pady=(0, 8), sticky="w")

        def make_copy(text):
            return lambda: (window.clipboard_clear(), window.clipboard_append(text))

        ctk.CTkButton(card, text="Copy Password", width=120, height=28,
                      command=make_copy(creds["Password"])).grid(row=2, column=1, padx=12, pady=(0, 8))

# ── Add ──────────────────────────────────────────────
def add():
    wb = website_input.get().strip()
    eu = username_input.get().strip()
    ps = password_input.get().strip()

    if not (wb and eu and ps):
        messagebox.showwarning("Missing fields", "Please fill in all fields.")
        return

    data = load_vault()
    data[wb] = {"Username/Email": eu, "Password": ps}
    save_vault(data)

    messagebox.showinfo("Saved", f"Password for '{wb}' saved!")
    website_input.delete(0, "end")
    username_input.delete(0, "end")
    password_input.delete(0, "end")

# ── UI Layout ────────────────────────────────────────

# Title
ctk.CTkLabel(window, text="🔐 Password Manager", font=("Courier", 20, "bold")).pack(pady=(20, 10))

# Search bar
search_frame = ctk.CTkFrame(window, fg_color="transparent")
search_frame.pack(fill="x", padx=20, pady=(0, 5))

search_input = ctk.CTkEntry(search_frame, placeholder_text="Search website...", height=38, font=LABEL_FONT)
search_input.pack(side="left", fill="x", expand=True, padx=(0, 8))

ctk.CTkButton(search_frame, text="Search", width=90, height=38, command=search).pack(side="right")

# Results scrollable area
results_frame = ctk.CTkScrollableFrame(window, height=220, label_text="Results")
results_frame.pack(fill="x", padx=20, pady=(0, 15))

# Divider label
ctk.CTkLabel(window, text="Add New Entry", font=("Courier", 14, "bold")).pack(pady=(5, 8))

# Input form
form = ctk.CTkFrame(window, fg_color="transparent")
form.pack(padx=20, fill="x")
form.columnconfigure(1, weight=1)

ctk.CTkLabel(form, text="Website:", font=LABEL_FONT, anchor="e").grid(row=0, column=0, padx=(0, 10), pady=6, sticky="e")
website_input = ctk.CTkEntry(form, height=35, font=LABEL_FONT)
website_input.grid(row=0, column=1, columnspan=2, sticky="ew", pady=6)

ctk.CTkLabel(form, text="Email/Username:", font=LABEL_FONT, anchor="e").grid(row=1, column=0, padx=(0, 10), pady=6, sticky="e")
username_input = ctk.CTkEntry(form, height=35, font=LABEL_FONT)
username_input.grid(row=1, column=1, columnspan=2, sticky="ew", pady=6)

ctk.CTkLabel(form, text="Password:", font=LABEL_FONT, anchor="e").grid(row=2, column=0, padx=(0, 10), pady=6, sticky="e")
password_input = ctk.CTkEntry(form, height=35, font=LABEL_FONT)
password_input.grid(row=2, column=1, sticky="ew", pady=6)
ctk.CTkButton(form, text="Generate", width=100, height=35, command=generate_and_show).grid(row=2, column=2, padx=(8, 0), pady=6)

# Add button
ctk.CTkButton(window, text="Add Entry", height=40, font=("Courier", 13, "bold"), command=add).pack(pady=20, padx=20, fill="x")

search()
window.mainloop()