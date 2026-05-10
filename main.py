import tkinter as tk
from tkinter import messagebox
import subprocess
import os
import sys


class StegoSuiteLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("Steganographie Suite")
        self.root.geometry("400x550")
        self.root.resizable(False, False)

        # Заголовок
        tk.Label(root, text="Steganographie Suite", font=('Arial', 14, 'bold')).pack(pady=10)
        tk.Label(root, text="entwickelt von Safwat Burkhonov", font=('Arial', 10, 'italic')).pack(pady=(0, 10))

        # Кнопки
        tools = [
            ("1. PNG Steganographie (LSB)", self.run_png),
            ("2. WAV Audio Steganographie", self.run_wav),
            ("3. JPEG Steganographie (steghide)", self.run_jpeg),
            ("4. EXIF Metadaten Steganographie", self.run_exif),
            ("5. PDF Steganographie (Eingebettet)", self.run_pdf),
            ("6. Video Steganographie (MP4 LSB)", self.run_video),
            ("7. Steganalyse (Chi-Quadrat / LSB)", self.run_steganalysis),
        ]

        for text, command in tools:
            btn = tk.Button(root, text=text, command=command,
                            font=('Arial', 10), bg="lightblue", width=35, height=2)
            btn.pack(pady=5)

        # Выход
        tk.Button(root, text="Beenden", command=root.quit, bg="lightcoral", width=20).pack(pady=20)

    def run_script(self, script_path):
        if not os.path.exists(script_path):
            messagebox.showerror("Fehler", f"Skript nicht gefunden:\n{script_path}")
            return
        try:
            subprocess.Popen([sys.executable, script_path])
        except Exception as e:
            messagebox.showerror("Fehler", str(e))

    def run_png(self):
        self.run_script("png_stego/stego_png_gui.py")

    def run_wav(self):
        self.run_script("wav_stego/wav_gui.py")

    def run_jpeg(self):
        self.run_script("jpeg_stego/stego_gui.py")

    def run_exif(self):
        self.run_script("exif_stego/exif_gui.py")

    def run_pdf(self):
        self.run_script("pdf_stego/pdf_stego_gui.py")

    def run_video(self):
        self.run_script("video_stego/video_stego_optimized.py")

    def run_steganalysis(self):
        self.run_script("steganalysis/steganalysis_gui.py")


if __name__ == "__main__":
    root = tk.Tk()
    app = StegoSuiteLauncher(root)
    root.mainloop()