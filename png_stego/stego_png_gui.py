import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image
import threading


def set_lsb(value, bit):
    return (value & 0b11111110) | bit


def get_lsb(value):
    return value & 1


def hide_file(cover, secret, output):
    img = Image.open(cover).convert('RGB')
    pixels = img.load()
    with open(secret, 'rb') as f:
        data = f.read()
    bits = []
    for byte in data:
        for i in range(7, -1, -1):
            bits.append((byte >> i) & 1)
    bits += [0] * 8
    idx = 0
    for y in range(img.height):
        for x in range(img.width):
            if idx >= len(bits):
                break
            r, g, b = pixels[x, y]
            r = set_lsb(r, bits[idx]);
            idx += 1
            if idx >= len(bits):
                pixels[x, y] = (r, g, b)
                break
            g = set_lsb(g, bits[idx]);
            idx += 1
            if idx >= len(bits):
                pixels[x, y] = (r, g, b)
                break
            b = set_lsb(b, bits[idx]);
            idx += 1
            pixels[x, y] = (r, g, b)
        else:
            continue
        break
    img.save(output)


def reveal_file(stego, output):
    img = Image.open(stego).convert('RGB')
    bits = []
    data = bytearray()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b = img.getpixel((x, y))
            bits.append(get_lsb(r))
            bits.append(get_lsb(g))
            bits.append(get_lsb(b))
            while len(bits) >= 8:
                byte = 0
                for i in range(8):
                    byte = (byte << 1) | bits[i]
                bits = bits[8:]
                if byte == 0 and len(data) > 0:
                    with open(output, 'wb') as f:
                        f.write(data)
                    return True
                data.append(byte)
    return False


class PNGStegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PNG Steganographie (LSB)")
        self.root.geometry("500x420")

        # Verstecken
        hide_frame = tk.LabelFrame(root, text="Datei in PNG verstecken")
        hide_frame.pack(fill="x", padx=10, pady=5)

        self.cover = tk.StringVar()
        self.secret = tk.StringVar()
        self.output = tk.StringVar()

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

        tk.Button(hide_frame, text="Verstecken", command=self.do_hide, bg="lightgreen").grid(row=row, column=1, pady=10)

        # Extrahieren
        extract_frame = tk.LabelFrame(root, text="Datei aus PNG extrahieren")
        extract_frame.pack(fill="x", padx=10, pady=5)

        self.stego = tk.StringVar()
        self.extract_out = tk.StringVar()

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

        tk.Button(extract_frame, text="Extrahieren", command=self.do_reveal, bg="lightblue").grid(row=row, column=1,
                                                                                                  pady=10)

    def do_hide(self):
        if not self.cover.get() or not self.secret.get() or not self.output.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                hide_file(self.cover.get(), self.secret.get(), self.output.get())
                messagebox.showinfo("Erfolg", f"Datei versteckt in {self.output.get()}")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()

    def do_reveal(self):
        if not self.stego.get() or not self.extract_out.get():
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                if reveal_file(self.stego.get(), self.extract_out.get()):
                    messagebox.showinfo("Erfolg", f"Datei extrahiert nach {self.extract_out.get()}")
                else:
                    messagebox.showerror("Fehler", "Keine versteckte Datei gefunden")
            except Exception as e:
                messagebox.showerror("Fehler", str(e))

        threading.Thread(target=run).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = PNGStegoGUI(root)
    root.mainloop()