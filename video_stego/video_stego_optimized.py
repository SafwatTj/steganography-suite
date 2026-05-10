import tkinter as tk
from tkinter import filedialog, messagebox
import cv2
import numpy as np
import threading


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
        # === Verstecken ===
        hide_frame = tk.LabelFrame(self.root, text="Datei in MP4 verstecken")
        hide_frame.pack(fill="x", padx=10, pady=5)

        row = 0
        tk.Label(hide_frame, text="MP4 Video:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.video_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Durchsuchen", command=self.select_video).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Geheime Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.secret_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Durchsuchen", command=self.select_secret).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Ausgabe MP4:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.output_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Speichern", command=self.select_output).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Button(hide_frame, text="Verstecken", command=self.hide_file, bg="lightgreen",
                  font=('Arial', 10, 'bold')).grid(row=row, column=1, pady=10)

        # === Extrahieren ===
        extract_frame = tk.LabelFrame(self.root, text="Datei aus MP4 extrahieren")
        extract_frame.pack(fill="x", padx=10, pady=5)

        row = 0
        tk.Label(extract_frame, text="MP4 mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.stego_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(extract_frame, text="Durchsuchen", command=self.select_stego).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(extract_frame, text="Extrahieren als:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.extract_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(extract_frame, text="Speichern", command=self.select_extract).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Button(extract_frame, text="Extrahieren", command=self.extract_file, bg="lightblue",
                  font=('Arial', 10, 'bold')).grid(row=row, column=1, pady=10)

    def select_video(self):
        self.video_path.set(filedialog.askopenfilename(filetypes=[("MP4", "*.mp4")]))

    def select_secret(self):
        self.secret_path.set(filedialog.askopenfilename())

    def select_output(self):
        self.output_path.set(filedialog.asksaveasfilename(defaultextension=".mp4", filetypes=[("MP4", "*.mp4")]))

    def select_stego(self):
        self.stego_path.set(filedialog.askopenfilename(filetypes=[("MP4", "*.mp4")]))

    def select_extract(self):
        self.extract_path.set(filedialog.asksaveasfilename())

    def set_lsb(self, value, bit):
        return (value & 0b11111110) | bit

    def get_lsb(self, value):
        return value & 1

    def hide_file(self):
        video_path = self.video_path.get()
        secret_path = self.secret_path.get()
        output_path = self.output_path.get()

        if not video_path or not secret_path or not output_path:
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                with open(secret_path, 'rb') as f:
                    secret_data = f.read()

                bits = []
                for byte in secret_data:
                    for i in range(7, -1, -1):
                        bits.append((byte >> i) & 1)
                bits += [0] * 8

                cap = cv2.VideoCapture(video_path)
                fps = int(cap.get(cv2.CAP_PROP_FPS))
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

                idx = 0
                total_bits = len(bits)

                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break

                    if idx < total_bits:
                        for row in range(frame.shape[0]):
                            for col in range(frame.shape[1]):
                                if idx >= total_bits:
                                    break
                                pixel = frame[row, col]
                                b, g, r = pixel
                                b = self.set_lsb(b, bits[idx])
                                frame[row, col] = (b, g, r)
                                idx += 1
                            if idx >= total_bits:
                                break

                    out.write(frame)

                cap.release()
                out.release()

                self.root.after(0, lambda: messagebox.showinfo("Erfolg", f"Datei versteckt in {output_path}"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Fehler", str(e)))

        threading.Thread(target=run).start()

    def extract_file(self):
        video_path = self.stego_path.get()
        output_path = self.extract_path.get()

        if not video_path or not output_path:
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                cap = cv2.VideoCapture(video_path)
                bits = []
                data = bytearray()

                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break

                    for row in range(frame.shape[0]):
                        for col in range(frame.shape[1]):
                            b, g, r = frame[row, col]
                            bits.append(self.get_lsb(b))

                            if len(bits) >= 8:
                                byte = 0
                                for i in range(8):
                                    byte = (byte << 1) | bits[i]
                                bits = bits[8:]

                                if byte == 0 and len(data) > 0:
                                    with open(output_path, 'wb') as f:
                                        f.write(data)
                                    cap.release()
                                    self.root.after(0, lambda: messagebox.showinfo("Erfolg",
                                                                                   f"Datei extrahiert nach {output_path}"))
                                    return
                                data.append(byte)

                cap.release()
                self.root.after(0, lambda: messagebox.showerror("Fehler", "Keine versteckte Datei gefunden"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Fehler", str(e)))

        threading.Thread(target=run).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = VideoStegoGUI(root)
    root.mainloop()