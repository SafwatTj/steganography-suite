import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import numpy as np
from PIL import Image
from scipy.stats import chi2
import threading


class SteganalysisGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Steganalyse (Chi-Quadrat / LSB)")
        self.root.geometry("650x550")

        self.image_path = tk.StringVar()

        self.create_widgets()

    def create_widgets(self):
        # Datei auswählen
        frame = tk.LabelFrame(self.root, text="Datei für Analyse auswählen")
        frame.pack(fill="x", padx=10, pady=10)

        tk.Entry(frame, textvariable=self.image_path, width=50).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(frame, text="Durchsuchen", command=self.select_file).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(frame, text="Analysieren", command=self.analyze, bg="lightblue").grid(row=0, column=2, padx=5, pady=5)

        # Ergebnis
        self.result_text = tk.Text(self.root, wrap=tk.WORD, height=20)
        self.result_text.pack(fill="both", expand=True, padx=10, pady=10)

    def select_file(self):
        path = filedialog.askopenfilename(filetypes=[("PNG/WAV", "*.png *.wav")])
        if path:
            self.image_path.set(path)

    def analyze(self):
        path = self.image_path.get()
        if not path:
            messagebox.showerror("Fehler", "Bitte eine Datei auswählen")
            return

        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, "Analyse läuft...\n")

        def run():
            if path.endswith('.png'):
                result = self.analyze_png(path)
            elif path.endswith('.wav'):
                result = self.analyze_wav(path)
            else:
                result = "Nicht unterstütztes Format. Bitte PNG oder WAV verwenden."

            self.root.after(0, lambda: self.result_text.delete(1.0, tk.END))
            self.root.after(0, lambda: self.result_text.insert(tk.END, result))

        threading.Thread(target=run).start()

    def analyze_png(self, path):
        try:
            img = Image.open(path).convert('RGB')
            pixels = np.array(img)
            report = []

            for channel_idx, channel_name in enumerate(['Rot', 'Grün', 'Blau']):
                channel = pixels[:, :, channel_idx].flatten()
                hist = np.bincount(channel, minlength=256)

                expected = hist.copy().astype(float)
                for i in range(1, 255):
                    expected[i] = (hist[i - 1] + hist[i] + hist[i + 1]) / 3

                chi2_val = 0
                for i in range(1, 255):
                    if expected[i] > 0:
                        chi2_val += (hist[i] - expected[i]) ** 2 / expected[i]

                p_value = 1 - chi2.cdf(chi2_val, 253)

                report.append(f"{channel_name} Kanal:")
                report.append(f"  p-Wert = {p_value:.10f}")
                if p_value < 0.05:
                    report.append(f"  ⚠️ VERDÄCHTIG – wahrscheinlich LSB-Versteck im {channel_name} Kanal")
                else:
                    report.append(f"  ✅ Natürliche Verteilung")
                report.append("")

            return "\n".join(report)
        except Exception as e:
            return f"Fehler: {e}"

    def analyze_wav(self, path):
        try:
            import wave
            wav = wave.open(path, 'rb')
            frames = wav.readframes(wav.getnframes())
            wav.close()

            samples = np.frombuffer(frames, dtype=np.int16)
            lsb = samples & 1

            zeros = np.sum(lsb == 0)
            ones = np.sum(lsb == 1)
            total = len(lsb)

            report = []
            report.append("LSB Analyse in WAV:")
            report.append(f"  Samples insgesamt: {total}")
            report.append(f"  LSB = 0: {zeros} ({zeros / total * 100:.2f}%)")
            report.append(f"  LSB = 1: {ones} ({ones / total * 100:.2f}%)")

            if abs(zeros / total - 0.5) > 0.05:
                report.append("  ⚠️ VERDÄCHTIG – LSB Verteilung weit von 50/50 entfernt")
            else:
                report.append("  ✅ Natürliche Verteilung (nahe 50/50)")

            return "\n".join(report)
        except Exception as e:
            return f"Fehler: {e}"


if __name__ == "__main__":
    root = tk.Tk()
    app = SteganalysisGUI(root)
    root.mainloop()