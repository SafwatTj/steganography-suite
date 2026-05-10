import tkinter as tk
from tkinter import filedialog, messagebox
import wave
import struct
import threading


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
        # Verstecken
        hide_frame = tk.LabelFrame(self.root, text="Datei in WAV verstecken")
        hide_frame.pack(fill="x", padx=10, pady=5)

        row = 0
        tk.Label(hide_frame, text="WAV Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.cover_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Durchsuchen", command=self.select_cover).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Geheime Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.secret_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Durchsuchen", command=self.select_secret).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Ausgabe (WAV):").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.output_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Speichern", command=self.select_output).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Button(hide_frame, text="Verstecken", command=self.hide_file, bg="lightgreen").grid(row=row, column=1,
                                                                                               pady=10)

        # Extrahieren
        extract_frame = tk.LabelFrame(self.root, text="Datei aus WAV extrahieren")
        extract_frame.pack(fill="x", padx=10, pady=5)

        row = 0
        tk.Label(extract_frame, text="WAV mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.stego_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(extract_frame, text="Durchsuchen", command=self.select_stego).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(extract_frame, text="Extrahieren als:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.extract_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(extract_frame, text="Speichern", command=self.select_extract).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Button(extract_frame, text="Extrahieren", command=self.extract_file, bg="lightblue").grid(row=row, column=1,
                                                                                                     pady=10)

    def select_cover(self):
        self.cover_path.set(filedialog.askopenfilename(filetypes=[("WAV", "*.wav")]))

    def select_secret(self):
        self.secret_path.set(filedialog.askopenfilename())

    def select_output(self):
        self.output_path.set(filedialog.asksaveasfilename(defaultextension=".wav", filetypes=[("WAV", "*.wav")]))

    def select_stego(self):
        self.stego_path.set(filedialog.askopenfilename(filetypes=[("WAV", "*.wav")]))

    def select_extract(self):
        self.extract_path.set(filedialog.asksaveasfilename())

    def set_lsb(self, value, bit):
        return (value & 0b1111111111111110) | bit

    def get_lsb(self, value):
        return value & 1

    def hide_file(self):
        cover = self.cover_path.get()
        secret = self.secret_path.get()
        output = self.output_path.get()

        if not cover or not secret or not output:
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                with open(secret, 'rb') as f:
                    secret_data = f.read()

                bits = []
                for byte in secret_data:
                    for i in range(7, -1, -1):
                        bits.append((byte >> i) & 1)
                bits += [0] * 8

                wav = wave.open(cover, 'rb')
                params = wav.getparams()
                frames = list(struct.unpack('<' + 'h' * wav.getnframes(), wav.readframes(wav.getnframes())))
                wav.close()

                if len(bits) > len(frames):
                    self.root.after(0, lambda: messagebox.showerror("Fehler", "Datei zu gross für diesen WAV"))
                    return

                for i in range(len(bits)):
                    frames[i] = self.set_lsb(frames[i], bits[i])

                new_wav = wave.open(output, 'wb')
                new_wav.setparams(params)
                new_wav.writeframes(struct.pack('<' + 'h' * len(frames), *frames))
                new_wav.close()

                self.root.after(0, lambda: messagebox.showinfo("Erfolg", f"Versteckt in {output}"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Fehler", str(e)))

        threading.Thread(target=run).start()

    def extract_file(self):
        stego = self.stego_path.get()
        output = self.extract_path.get()

        if not stego or not output:
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                wav = wave.open(stego, 'rb')
                frames = list(struct.unpack('<' + 'h' * wav.getnframes(), wav.readframes(wav.getnframes())))
                wav.close()

                bits = []
                data = bytearray()

                for frame in frames:
                    bits.append(self.get_lsb(frame))

                    if len(bits) >= 8:
                        byte = 0
                        for i in range(8):
                            byte = (byte << 1) | bits[i]
                        bits = bits[8:]

                        if byte == 0 and len(data) > 0:
                            with open(output, 'wb') as f:
                                f.write(data)
                            self.root.after(0, lambda: messagebox.showinfo("Erfolg", f"Extrahiert nach {output}"))
                            return
                        data.append(byte)

                self.root.after(0, lambda: messagebox.showerror("Fehler", "Keine versteckte Datei gefunden"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Fehler", str(e)))

        threading.Thread(target=run).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = WavStegoGUI(root)
    root.mainloop()