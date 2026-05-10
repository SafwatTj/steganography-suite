import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import os
import sys
import threading
import wave
import struct
from PIL import Image
import cv2
import numpy as np
from scipy.stats import chi2
import piexif
from PyPDF2 import PdfReader, PdfWriter


# ==================== PNG STEGO ====================
class PNGStegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PNG Steganographie (LSB)")
        self.root.geometry("500x420")

        self.cover = tk.StringVar()
        self.secret = tk.StringVar()
        self.output = tk.StringVar()
        self.stego = tk.StringVar()
        self.extract_out = tk.StringVar()

        self.create_widgets()

    def create_widgets(self):
        hide_frame = tk.LabelFrame(self.root, text="Datei in PNG verstecken")
        hide_frame.pack(fill="x", padx=10, pady=5)

        row = 0
        tk.Label(hide_frame, text="PNG Bild:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.cover, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Durchsuchen",
                  command=lambda: self.cover.set(filedialog.askopenfilename(filetypes=[("PNG", "*.png")]))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Geheime Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.secret, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Durchsuchen", command=lambda: self.secret.set(filedialog.askopenfilename())).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Ausgabe PNG:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.output, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Speichern",
                  command=lambda: self.output.set(filedialog.asksaveasfilename(defaultextension=".png"))).grid(row=row,
                                                                                                               column=2,
                                                                                                               padx=5,
                                                                                                               pady=5)
        row += 1

        tk.Button(hide_frame, text="Verstecken", command=self.hide, bg="lightgreen").grid(row=row, column=1, pady=10)

        extract_frame = tk.LabelFrame(self.root, text="Datei aus PNG extrahieren")
        extract_frame.pack(fill="x", padx=10, pady=5)

        row = 0
        tk.Label(extract_frame, text="PNG mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.stego, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(extract_frame, text="Durchsuchen",
                  command=lambda: self.stego.set(filedialog.askopenfilename(filetypes=[("PNG", "*.png")]))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(extract_frame, text="Extrahieren als:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.extract_out, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(extract_frame, text="Speichern",
                  command=lambda: self.extract_out.set(filedialog.asksaveasfilename())).grid(row=row, column=2, padx=5,
                                                                                             pady=5)
        row += 1

        tk.Button(extract_frame, text="Extrahieren", command=self.extract, bg="lightblue").grid(row=row, column=1,
                                                                                                pady=10)

    def set_lsb(self, v, b):
        return (v & 0b11111110) | b

    def get_lsb(self, v):
        return v & 1

    def hide(self):
        if not self.cover.get() or not self.secret.get() or not self.output.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                img = Image.open(self.cover.get()).convert('RGB')
                pix = img.load()
                with open(self.secret.get(), 'rb') as f:
                    data = f.read()
                bits = []
                for b in data:
                    for i in range(7, -1, -1): bits.append((b >> i) & 1)
                bits += [0] * 8
                idx = 0
                for y in range(img.height):
                    for x in range(img.width):
                        if idx >= len(bits): break
                        r, g, b = pix[x, y]
                        r = self.set_lsb(r, bits[idx]);
                        idx += 1
                        if idx >= len(bits):
                            pix[x, y] = (r, g, b);
                            break
                        g = self.set_lsb(g, bits[idx]);
                        idx += 1
                        if idx >= len(bits):
                            pix[x, y] = (r, g, b);
                            break
                        b = self.set_lsb(b, bits[idx]);
                        idx += 1
                        pix[x, y] = (r, g, b)
                    else:
                        continue
                    break
                img.save(self.output.get())
                messagebox.showinfo("Erfolg", f"Versteckt in {self.output.get()}")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()

    def extract(self):
        if not self.stego.get() or not self.extract_out.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                img = Image.open(self.stego.get()).convert('RGB')
                bits = []
                data = bytearray()
                for y in range(img.height):
                    for x in range(img.width):
                        r, g, b = img.getpixel((x, y))
                        bits.append(self.get_lsb(r))
                        bits.append(self.get_lsb(g))
                        bits.append(self.get_lsb(b))
                        while len(bits) >= 8:
                            byte = 0
                            for i in range(8): byte = (byte << 1) | bits[i]
                            bits = bits[8:]
                            if byte == 0 and len(data) > 0:
                                with open(self.extract_out.get(), 'wb') as f: f.write(data)
                                messagebox.showinfo("Erfolg", f"Extrahiert nach {self.extract_out.get()}")
                                return
                            data.append(byte)
                messagebox.showerror("Fehler", "Keine Daten gefunden")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()


# ==================== WAV STEGO ====================
class WavStegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("WAV Audio Steganographie (LSB)")
        self.root.geometry("600x500")
        self.cover_path = tk.StringVar()
        self.secret_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.stego_path = tk.StringVar()
        self.extract_path = tk.StringVar()
        self.create_widgets()

    def create_widgets(self):
        hide = tk.LabelFrame(self.root, text="Datei in WAV verstecken")
        hide.pack(fill="x", padx=10, pady=5)
        row = 0
        tk.Label(hide, text="WAV Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.cover_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Durchsuchen",
                  command=lambda: self.cover_path.set(filedialog.askopenfilename(filetypes=[("WAV", "*.wav")]))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(hide, text="Geheime Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.secret_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Durchsuchen", command=lambda: self.secret_path.set(filedialog.askopenfilename())).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(hide, text="Ausgabe (WAV):").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.output_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Speichern",
                  command=lambda: self.output_path.set(filedialog.asksaveasfilename(defaultextension=".wav"))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Button(hide, text="Verstecken", command=self.hide, bg="lightgreen").grid(row=row, column=1, pady=10)

        ext = tk.LabelFrame(self.root, text="Datei aus WAV extrahieren")
        ext.pack(fill="x", padx=10, pady=5)
        row = 0
        tk.Label(ext, text="WAV mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(ext, textvariable=self.stego_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(ext, text="Durchsuchen",
                  command=lambda: self.stego_path.set(filedialog.askopenfilename(filetypes=[("WAV", "*.wav")]))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(ext, text="Extrahieren als:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(ext, textvariable=self.extract_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(ext, text="Speichern", command=lambda: self.extract_path.set(filedialog.asksaveasfilename())).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Button(ext, text="Extrahieren", command=self.extract, bg="lightblue").grid(row=row, column=1, pady=10)

    def set_lsb(self, v, b):
        return (v & 0b1111111111111110) | b

    def get_lsb(self, v):
        return v & 1

    def hide(self):
        if not self.cover_path.get() or not self.secret_path.get() or not self.output_path.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen");
            return

        def run():
            try:
                with open(self.secret_path.get(), 'rb') as f:
                    data = f.read()
                bits = []
                for b in data:
                    for i in range(7, -1, -1): bits.append((b >> i) & 1)
                bits += [0] * 8
                wav = wave.open(self.cover_path.get(), 'rb')
                params = wav.getparams()
                frames = list(struct.unpack('<' + 'h' * wav.getnframes(), wav.readframes(wav.getnframes())))
                wav.close()
                if len(bits) > len(frames):
                    messagebox.showerror("Fehler", "Datei zu gross");
                    return
                for i in range(len(bits)): frames[i] = self.set_lsb(frames[i], bits[i])
                out = wave.open(self.output_path.get(), 'wb')
                out.setparams(params)
                out.writeframes(struct.pack('<' + 'h' * len(frames), *frames))
                out.close()
                messagebox.showinfo("Erfolg", f"Versteckt in {self.output_path.get()}")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()

    def extract(self):
        if not self.stego_path.get() or not self.extract_path.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen");
            return

        def run():
            try:
                wav = wave.open(self.stego_path.get(), 'rb')
                frames = list(struct.unpack('<' + 'h' * wav.getnframes(), wav.readframes(wav.getnframes())))
                wav.close()
                bits = []
                data = bytearray()
                for frm in frames:
                    bits.append(self.get_lsb(frm))
                    if len(bits) >= 8:
                        byte = 0
                        for i in range(8): byte = (byte << 1) | bits[i]
                        bits = bits[8:]
                        if byte == 0 and len(data) > 0:
                            with open(self.extract_path.get(), 'wb') as f: f.write(data)
                            messagebox.showinfo("Erfolg", f"Extrahiert nach {self.extract_path.get()}")
                            return
                        data.append(byte)
                messagebox.showerror("Fehler", "Keine Daten gefunden")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()


# ==================== JPEG STEGO ====================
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
        hide = tk.LabelFrame(self.root, text="Datei in JPEG verstecken")
        hide.pack(fill="x", padx=10, pady=5)
        row = 0
        tk.Label(hide, text="JPEG Bild:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.cover_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Durchsuchen",
                  command=lambda: self.cover_path.set(filedialog.askopenfilename(filetypes=[("JPEG", "*.jpg")]))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(hide, text="Geheime Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.secret_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Durchsuchen", command=lambda: self.secret_path.set(filedialog.askopenfilename())).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(hide, text="Ausgabe (JPEG):").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.output_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Speichern",
                  command=lambda: self.output_path.set(filedialog.asksaveasfilename(defaultextension=".jpg"))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(hide, text="Passwort (optional):").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.password_hide, width=30, show="*").grid(row=row, column=1, padx=5, pady=5)
        row += 1
        tk.Button(hide, text="Verstecken", command=self.hide, bg="lightgreen").grid(row=row, column=1, pady=10)

        ext = tk.LabelFrame(self.root, text="Datei aus JPEG extrahieren")
        ext.pack(fill="x", padx=10, pady=5)
        row = 0
        tk.Label(ext, text="JPEG mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(ext, textvariable=self.stego_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(ext, text="Durchsuchen",
                  command=lambda: self.stego_path.set(filedialog.askopenfilename(filetypes=[("JPEG", "*.jpg")]))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(ext, text="Extrahieren als:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(ext, textvariable=self.extract_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(ext, text="Speichern", command=lambda: self.extract_path.set(filedialog.asksaveasfilename())).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(ext, text="Passwort:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(ext, textvariable=self.password_extract, width=30, show="*").grid(row=row, column=1, padx=5, pady=5)
        row += 1
        tk.Button(ext, text="Extrahieren", command=self.extract, bg="lightblue").grid(row=row, column=1, pady=10)

    def hide(self):
        if not self.cover_path.get() or not self.secret_path.get() or not self.output_path.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen");
            return

        def run():
            try:
                cmd = ["wsl", "-d", "Ubuntu", "steghide", "embed", "-cf", self.to_wsl(self.cover_path.get()), "-ef",
                       self.to_wsl(self.secret_path.get()), "-sf", self.to_wsl(self.output_path.get())]
                if self.password_hide.get(): cmd += ["-p", self.password_hide.get()]
                res = subprocess.run(cmd, capture_output=True, text=True)
                if res.returncode == 0:
                    messagebox.showinfo("Erfolg", f"Versteckt in {self.output_path.get()}")
                else:
                    messagebox.showerror("Fehler", res.stderr)
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()

    def extract(self):
        if not self.stego_path.get() or not self.extract_path.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen");
            return

        def run():
            try:
                cmd = ["wsl", "-d", "Ubuntu", "steghide", "extract", "-sf", self.to_wsl(self.stego_path.get()), "-xf",
                       self.to_wsl(self.extract_path.get())]
                if self.password_extract.get(): cmd += ["-p", self.password_extract.get()]
                res = subprocess.run(cmd, capture_output=True, text=True)
                if res.returncode == 0:
                    messagebox.showinfo("Erfolg", f"Extrahiert nach {self.extract_path.get()}")
                else:
                    messagebox.showerror("Fehler", res.stderr)
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()

    def to_wsl(self, path):
        path = os.path.abspath(path)
        drive = path[0].lower()
        rest = path[3:].replace("\\", "/")
        return f"/mnt/{drive}/{rest}"


# ==================== EXIF STEGO ====================
class ExifStegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("EXIF Metadaten Steganographie")
        self.root.geometry("650x550")
        self.image_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.stego_path = tk.StringVar()
        self.create_widgets()

    def create_widgets(self):
        nb = ttk.Notebook(self.root)
        nb.pack(fill='both', expand=True, padx=10, pady=5)
        self.tab_hide = ttk.Frame(nb)
        nb.add(self.tab_hide, text="Text in EXIF verstecken")
        row = 0
        tk.Label(self.tab_hide, text="Bild (JPEG/PNG):").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(self.tab_hide, textvariable=self.image_path, width=50).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(self.tab_hide, text="Durchsuchen", command=lambda: self.image_path.set(
            filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png")]))).grid(row=row, column=2, padx=5,
                                                                                            pady=5)
        row += 1
        tk.Label(self.tab_hide, text="Geheimer Text:").grid(row=row, column=0, sticky='nw', padx=5, pady=5)
        self.text_to_hide = tk.Text(self.tab_hide, width=50, height=10)
        self.text_to_hide.grid(row=row, column=1, padx=5, pady=5)
        row += 1
        tk.Label(self.tab_hide, text="Ausgabe Bild:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(self.tab_hide, textvariable=self.output_path, width=50).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(self.tab_hide, text="Speichern",
                  command=lambda: self.output_path.set(filedialog.asksaveasfilename(defaultextension=".jpg"))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Button(self.tab_hide, text="Verstecken", command=self.hide, bg="lightgreen").grid(row=row, column=1, pady=20)

        self.tab_extract = ttk.Frame(nb)
        nb.add(self.tab_extract, text="Text aus EXIF extrahieren")
        row = 0
        tk.Label(self.tab_extract, text="Bild mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(self.tab_extract, textvariable=self.stego_path, width=50).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(self.tab_extract, text="Durchsuchen", command=lambda: self.stego_path.set(
            filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png")]))).grid(row=row, column=2, padx=5,
                                                                                            pady=5)
        row += 1
        tk.Label(self.tab_extract, text="Extrahierten Text:").grid(row=row, column=0, sticky='nw', padx=5, pady=5)
        self.revealed_text = tk.Text(self.tab_extract, width=50, height=10)
        self.revealed_text.grid(row=row, column=1, padx=5, pady=5)
        row += 1
        tk.Button(self.tab_extract, text="Extrahieren", command=self.extract, bg="lightblue").grid(row=row, column=1,
                                                                                                   pady=20)

    def hide(self):
        if not self.image_path.get() or not self.text_to_hide.get("1.0", tk.END).strip() or not self.output_path.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen");
            return

        def run():
            try:
                img = Image.open(self.image_path.get())
                exif_raw = img.info.get('exif')
                if exif_raw:
                    exif_dict = piexif.load(exif_raw)
                else:
                    exif_dict = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}, "thumbnail": None}
                exif_dict["Exif"][0x9286] = self.text_to_hide.get("1.0", tk.END).strip().encode('utf-8')
                exif_bytes = piexif.dump(exif_dict)
                img.save(self.output_path.get(), exif=exif_bytes)
                messagebox.showinfo("Erfolg", f"Text versteckt in {self.output_path.get()}")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()

    def extract(self):
        if not self.stego_path.get():
            messagebox.showerror("Fehler", "Bitte Bild auswählen");
            return

        def run():
            try:
                img = Image.open(self.stego_path.get())
                exif_raw = img.info.get('exif')
                if not exif_raw: messagebox.showinfo("Ergebnis", "Keine EXIF Daten"); return
                exif_dict = piexif.load(exif_raw)
                if 0x9286 in exif_dict["Exif"]:
                    secret = exif_dict["Exif"][0x9286].decode('utf-8')
                    self.revealed_text.delete("1.0", tk.END)
                    self.revealed_text.insert("1.0", secret)
                else:
                    messagebox.showinfo("Ergebnis", "Keine Nachricht gefunden")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()


# ==================== PDF STEGO ====================
class PDFStegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Steganographie (Eingebettet)")
        self.root.geometry("550x450")
        self.cover_path = tk.StringVar()
        self.secret_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.stego_path = tk.StringVar()
        self.extract_path = tk.StringVar()
        self.create_widgets()

    def create_widgets(self):
        hide = tk.LabelFrame(self.root, text="Datei in PDF verstecken")
        hide.pack(fill="x", padx=10, pady=5)
        row = 0
        tk.Label(hide, text="PDF Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.cover_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Durchsuchen",
                  command=lambda: self.cover_path.set(filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")]))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(hide, text="Geheime Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.secret_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Durchsuchen", command=lambda: self.secret_path.set(filedialog.askopenfilename())).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(hide, text="Ausgabe PDF:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.output_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Speichern",
                  command=lambda: self.output_path.set(filedialog.asksaveasfilename(defaultextension=".pdf"))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Button(hide, text="Verstecken", command=self.hide, bg="lightgreen").grid(row=row, column=1, pady=10)

        ext = tk.LabelFrame(self.root, text="Datei aus PDF extrahieren")
        ext.pack(fill="x", padx=10, pady=5)
        row = 0
        tk.Label(ext, text="PDF mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(ext, textvariable=self.stego_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(ext, text="Durchsuchen",
                  command=lambda: self.stego_path.set(filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")]))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(ext, text="Extrahieren als:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(ext, textvariable=self.extract_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(ext, text="Speichern", command=lambda: self.extract_path.set(filedialog.asksaveasfilename())).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Button(ext, text="Extrahieren", command=self.extract, bg="lightblue").grid(row=row, column=1, pady=10)

    def hide(self):
        if not self.cover_path.get() or not self.secret_path.get() or not self.output_path.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen");
            return

        def run():
            try:
                reader = PdfReader(self.cover_path.get())
                writer = PdfWriter()
                for p in reader.pages: writer.add_page(p)
                with open(self.secret_path.get(), 'rb') as f:
                    data = f.read()
                writer.add_attachment(os.path.basename(self.secret_path.get()), data)
                with open(self.output_path.get(), 'wb') as f:
                    writer.write(f)
                messagebox.showinfo("Erfolg", f"Versteckt in {self.output_path.get()}")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()

    def extract(self):
        if not self.stego_path.get() or not self.extract_path.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen");
            return

        def run():
            try:
                reader = PdfReader(self.stego_path.get())
                if hasattr(reader, 'attachments') and reader.attachments:
                    for name, data in reader.attachments.items():
                        with open(self.extract_path.get(), 'wb') as f: f.write(data)
                        messagebox.showinfo("Erfolg", f"Extrahiert nach {self.extract_path.get()}")
                        return
                    messagebox.showerror("Fehler", "Keine Anhänge gefunden")
                else:
                    messagebox.showerror("Fehler", "Keine eingebetteten Dateien")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()


# ==================== VIDEO STEGO ====================
class VideoStegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Video Steganographie (MP4 LSB)")
        self.root.geometry("600x500")
        self.video_path = tk.StringVar()
        self.secret_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.stego_path = tk.StringVar()
        self.extract_path = tk.StringVar()
        self.create_widgets()

    def create_widgets(self):
        hide = tk.LabelFrame(self.root, text="Datei in MP4 verstecken")
        hide.pack(fill="x", padx=10, pady=5)
        row = 0
        tk.Label(hide, text="MP4 Video:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.video_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Durchsuchen",
                  command=lambda: self.video_path.set(filedialog.askopenfilename(filetypes=[("MP4", "*.mp4")]))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(hide, text="Geheime Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.secret_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Durchsuchen", command=lambda: self.secret_path.set(filedialog.askopenfilename())).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(hide, text="Ausgabe MP4:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide, textvariable=self.output_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide, text="Speichern",
                  command=lambda: self.output_path.set(filedialog.asksaveasfilename(defaultextension=".mp4"))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Button(hide, text="Verstecken", command=self.hide, bg="lightgreen").grid(row=row, column=1, pady=10)

        ext = tk.LabelFrame(self.root, text="Datei aus MP4 extrahieren")
        ext.pack(fill="x", padx=10, pady=5)
        row = 0
        tk.Label(ext, text="MP4 mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(ext, textvariable=self.stego_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(ext, text="Durchsuchen",
                  command=lambda: self.stego_path.set(filedialog.askopenfilename(filetypes=[("MP4", "*.mp4")]))).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Label(ext, text="Extrahieren als:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(ext, textvariable=self.extract_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(ext, text="Speichern", command=lambda: self.extract_path.set(filedialog.asksaveasfilename())).grid(
            row=row, column=2, padx=5, pady=5)
        row += 1
        tk.Button(ext, text="Extrahieren", command=self.extract, bg="lightblue").grid(row=row, column=1, pady=10)

    def set_lsb(self, v, b):
        return (v & 0b11111110) | b

    def get_lsb(self, v):
        return v & 1

    def hide(self):
        if not self.video_path.get() or not self.secret_path.get() or not self.output_path.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen");
            return

        def run():
            try:
                with open(self.secret_path.get(), 'rb') as f:
                    data = f.read()
                bits = []
                for b in data:
                    for i in range(7, -1, -1): bits.append((b >> i) & 1)
                bits += [0] * 8
                cap = cv2.VideoCapture(self.video_path.get())
                fps = int(cap.get(cv2.CAP_PROP_FPS))
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                out = cv2.VideoWriter(self.output_path.get(), cv2.VideoWriter_fourcc(*'mp4v'), fps, (w, h))
                idx = 0
                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret: break
                    if idx < len(bits):
                        for row in range(h):
                            for col in range(w):
                                if idx >= len(bits): break
                                b, g, r = frame[row, col]
                                b = self.set_lsb(b, bits[idx]);
                                idx += 1
                                frame[row, col] = (b, g, r)
                            if idx >= len(bits): break
                    out.write(frame)
                cap.release()
                out.release()
                messagebox.showinfo("Erfolg", f"Versteckt in {self.output_path.get()}")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()

    def extract(self):
        if not self.stego_path.get() or not self.extract_path.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen");
            return

        def run():
            try:
                cap = cv2.VideoCapture(self.stego_path.get())
                bits = []
                data = bytearray()
                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret: break
                    for row in range(frame.shape[0]):
                        for col in range(frame.shape[1]):
                            b, g, r = frame[row, col]
                            bits.append(self.get_lsb(b))
                            if len(bits) >= 8:
                                byte = 0
                                for i in range(8): byte = (byte << 1) | bits[i]
                                bits = bits[8:]
                                if byte == 0 and len(data) > 0:
                                    with open(self.extract_path.get(), 'wb') as f: f.write(data)
                                    cap.release()
                                    messagebox.showinfo("Erfolg", f"Extrahiert nach {self.extract_path.get()}")
                                    return
                                data.append(byte)
                cap.release()
                messagebox.showerror("Fehler", "Keine Daten gefunden")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()


# ==================== STEGANALYSIS ====================
class SteganalysisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Steganalyse (Chi-Quadrat / LSB)")
        self.root.geometry("650x550")
        self.file_path = tk.StringVar()
        self.create_widgets()

    def create_widgets(self):
        frame = tk.LabelFrame(self.root, text="Datei für Analyse auswählen")
        frame.pack(fill="x", padx=10, pady=10)
        tk.Entry(frame, textvariable=self.file_path, width=50).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(frame, text="Durchsuchen", command=self.select).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(frame, text="Analysieren", command=self.analyze, bg="lightblue").grid(row=0, column=2, padx=5, pady=5)
        self.result = tk.Text(self.root, wrap=tk.WORD, height=20)
        self.result.pack(fill="both", expand=True, padx=10, pady=10)

    def select(self):
        p = filedialog.askopenfilename(filetypes=[("PNG/WAV", "*.png *.wav")])
        if p: self.file_path.set(p)

    def analyze(self):
        path = self.file_path.get()
        if not path: messagebox.showerror("Fehler", "Bitte Datei auswählen"); return
        self.result.delete(1.0, tk.END)
        self.result.insert(tk.END, "Analyse läuft...\n")

        def run():
            if path.endswith('.png'):
                res = self.analyze_png(path)
            elif path.endswith('.wav'):
                res = self.analyze_wav(path)
            else:
                res = "Nicht unterstütztes Format"
            self.result.after(0, lambda: self.result.delete(1.0, tk.END))
            self.result.after(0, lambda: self.result.insert(tk.END, res))

        threading.Thread(target=run).start()

    def analyze_png(self, path):
        try:
            img = Image.open(path).convert('RGB')
            pix = np.array(img)
            report = []
            for idx, name in enumerate(['Rot', 'Grün', 'Blau']):
                ch = pix[:, :, idx].flatten()
                hist = np.bincount(ch, minlength=256)
                exp = hist.astype(float)
                for i in range(1, 255): exp[i] = (hist[i - 1] + hist[i] + hist[i + 1]) / 3
                chi2_val = 0
                for i in range(1, 255):
                    if exp[i] > 0: chi2_val += (hist[i] - exp[i]) ** 2 / exp[i]
                p_val = 1 - chi2.cdf(chi2_val, 253)
                report.append(f"{name} Kanal:\n  p-Wert = {p_val:.10f}")
                if p_val < 0.05:
                    report[-1] += "\n  ⚠️ VERDÄCHTIG"
                else:
                    report[-1] += "\n  ✅ Natürliche Verteilung"
                report.append("")
            return "\n".join(report)
        except Exception as e:
            return f"Fehler: {e}"

    def analyze_wav(self, path):
        try:
            wav = wave.open(path, 'rb')
            frames = wav.readframes(wav.getnframes())
            wav.close()
            samples = np.frombuffer(frames, dtype=np.int16)
            lsb = samples & 1
            zeros = np.sum(lsb == 0)
            ones = np.sum(lsb == 1)
            total = len(lsb)
            report = [
                f"LSB Analyse:\n  Total: {total}\n  0: {zeros} ({zeros / total * 100:.2f}%)\n  1: {ones} ({ones / total * 100:.2f}%)"]
            if abs(zeros / total - 0.5) > 0.05:
                report.append("  ⚠️ VERDÄCHTIG")
            else:
                report.append("  ✅ Natürliche Verteilung")
            return "\n".join(report)
        except Exception as e:
            return f"Fehler: {e}"


# ==================== LAUNCHER ====================
class Launcher:
    def __init__(self, root):
        self.root = root
        self.root.title("Steganographie Suite")
        self.root.geometry("400x550")
        self.root.resizable(False, False)
        tk.Label(root, text="Steganographie Suite", font=('Arial', 14, 'bold')).pack(pady=10)
        tk.Label(root, text="entwickelt von Safwat Burkhonov", font=('Arial', 10, 'italic')).pack(pady=(0, 10))
        btns = [
            ("PNG Steganographie (LSB)", self.open_png),
            ("WAV Audio Steganographie", self.open_wav),
            ("JPEG Steganographie (steghide)", self.open_jpeg),
            ("EXIF Metadaten Steganographie", self.open_exif),
            ("PDF Steganographie (Eingebettet)", self.open_pdf),
            ("Video Steganographie (MP4 LSB)", self.open_video),
            ("Steganalyse (Chi-Quadrat / LSB)", self.open_steg),
        ]
        for text, cmd in btns:
            tk.Button(root, text=text, command=cmd, width=35, height=2, bg="lightblue").pack(pady=5)
        tk.Button(root, text="Beenden", command=root.quit, bg="lightcoral", width=20).pack(pady=20)

    def open_png(self): PNGStegoGUI(tk.Toplevel(self.root))

    def open_wav(self): WavStegoGUI(tk.Toplevel(self.root))

    def open_jpeg(self): JPEGStegoGUI(tk.Toplevel(self.root))

    def open_exif(self): ExifStegoGUI(tk.Toplevel(self.root))

    def open_pdf(self): PDFStegoGUI(tk.Toplevel(self.root))

    def open_video(self): VideoStegoGUI(tk.Toplevel(self.root))

    def open_steg(self): SteganalysisGUI(tk.Toplevel(self.root))


if __name__ == "__main__":
    root = tk.Tk()
    app = Launcher(root)
    root.mainloop()