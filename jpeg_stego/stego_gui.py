import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import threading
import os


class JPEGStegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("JPEG Steganographie (steghide)")
        self.root.geometry("600x500")

        self.cover_path = tk.StringVar()
        self.secret_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.stego_path = tk.StringVar()
        self.extract_path = tk.StringVar()
        self.password_hide = tk.StringVar()
        self.password_extract = tk.StringVar()

        self.create_widgets()

    def create_widgets(self):
        # Verstecken
        hide_frame = tk.LabelFrame(self.root, text="Datei in JPEG verstecken")
        hide_frame.pack(fill="x", padx=10, pady=5)

        row = 0
        tk.Label(hide_frame, text="JPEG Bild:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.cover_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Durchsuchen", command=self.select_cover).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Geheime Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.secret_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Durchsuchen", command=self.select_secret).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Ausgabe (JPEG):").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.output_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Speichern", command=self.select_output).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Passwort (optional):").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.password_hide, width=30, show="*").grid(row=row, column=1, padx=5,
                                                                                       pady=5)
        row += 1

        tk.Button(hide_frame, text="Verstecken", command=self.hide_file, bg="lightgreen").grid(row=row, column=1,
                                                                                               pady=10)

        # Extrahieren
        extract_frame = tk.LabelFrame(self.root, text="Datei aus JPEG extrahieren")
        extract_frame.pack(fill="x", padx=10, pady=5)

        row = 0
        tk.Label(extract_frame, text="JPEG mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.stego_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(extract_frame, text="Durchsuchen", command=self.select_stego).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(extract_frame, text="Extrahieren als:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.extract_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(extract_frame, text="Speichern", command=self.select_extract).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(extract_frame, text="Passwort:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.password_extract, width=30, show="*").grid(row=row, column=1, padx=5,
                                                                                             pady=5)
        row += 1

        tk.Button(extract_frame, text="Extrahieren", command=self.extract_file, bg="lightblue").grid(row=row, column=1,
                                                                                                     pady=10)

    def select_cover(self):
        self.cover_path.set(filedialog.askopenfilename(filetypes=[("JPEG", "*.jpg *.jpeg")]))

    def select_secret(self):
        self.secret_path.set(filedialog.askopenfilename())

    def select_output(self):
        self.output_path.set(filedialog.asksaveasfilename(defaultextension=".jpg", filetypes=[("JPEG", "*.jpg")]))

    def select_stego(self):
        self.stego_path.set(filedialog.askopenfilename(filetypes=[("JPEG", "*.jpg")]))

    def select_extract(self):
        self.extract_path.set(filedialog.asksaveasfilename())

    def hide_file(self):
        cover = self.cover_path.get()
        secret = self.secret_path.get()
        output = self.output_path.get()
        password = self.password_hide.get()

        if not cover or not secret or not output:
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                cmd = ["wsl", "-d", "Ubuntu", "steghide", "embed",
                       "-cf", self.to_wsl_path(cover),
                       "-ef", self.to_wsl_path(secret),
                       "-sf", self.to_wsl_path(output)]
                if password:
                    cmd += ["-p", password]

                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    self.root.after(0, lambda: messagebox.showinfo("Erfolg", f"Versteckt in {output}"))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Fehler", result.stderr))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Fehler", str(e)))

        threading.Thread(target=run).start()

    def extract_file(self):
        stego = self.stego_path.get()
        output = self.extract_path.get()
        password = self.password_extract.get()

        if not stego or not output:
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                cmd = ["wsl", "-d", "Ubuntu", "steghide", "extract",
                       "-sf", self.to_wsl_path(stego),
                       "-xf", self.to_wsl_path(output)]
                if password:
                    cmd += ["-p", password]

                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    self.root.after(0, lambda: messagebox.showinfo("Erfolg", f"Extrahiert nach {output}"))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Fehler", result.stderr))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Fehler", str(e)))

        threading.Thread(target=run).start()

    def to_wsl_path(self, path):
        path = os.path.abspath(path)
        drive = path[0].lower()
        rest = path[3:].replace("\\", "/")
        return f"/mnt/{drive}/{rest}"


if __name__ == "__main__":
    root = tk.Tk()
    app = JPEGStegoGUI(root)
    root.mainloop()