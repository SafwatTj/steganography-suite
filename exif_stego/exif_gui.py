import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image
import piexif
import threading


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
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill='both', expand=True, padx=10, pady=5)

        # Verstecken Tab
        self.tab_hide = ttk.Frame(notebook)
        notebook.add(self.tab_hide, text="Text in EXIF verstecken")
        self.create_hide_tab()

        # Extrahieren Tab
        self.tab_extract = ttk.Frame(notebook)
        notebook.add(self.tab_extract, text="Text aus EXIF extrahieren")
        self.create_extract_tab()

    def create_hide_tab(self):
        row = 0
        tk.Label(self.tab_hide, text="Bild (JPEG/PNG):").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(self.tab_hide, textvariable=self.image_path, width=50).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(self.tab_hide, text="Durchsuchen", command=self.select_image).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(self.tab_hide, text="Geheimer Text:").grid(row=row, column=0, sticky='nw', padx=5, pady=5)
        self.text_to_hide = tk.Text(self.tab_hide, width=50, height=10)
        self.text_to_hide.grid(row=row, column=1, padx=5, pady=5)
        row += 1

        tk.Label(self.tab_hide, text="Ausgabe Bild:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(self.tab_hide, textvariable=self.output_path, width=50).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(self.tab_hide, text="Speichern", command=self.select_output).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Button(self.tab_hide, text="Verstecken", command=self.hide_text, bg="lightgreen",
                  font=('Arial', 10, 'bold')).grid(row=row, column=1, pady=20)

    def create_extract_tab(self):
        row = 0
        tk.Label(self.tab_extract, text="Bild mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(self.tab_extract, textvariable=self.stego_path, width=50).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(self.tab_extract, text="Durchsuchen", command=self.select_stego).grid(row=row, column=2, padx=5,
                                                                                        pady=5)
        row += 1

        tk.Label(self.tab_extract, text="Extrahierten Text:").grid(row=row, column=0, sticky='nw', padx=5, pady=5)
        self.revealed_text = tk.Text(self.tab_extract, width=50, height=10)
        self.revealed_text.grid(row=row, column=1, padx=5, pady=5)
        row += 1

        tk.Button(self.tab_extract, text="Extrahieren", command=self.reveal_text, bg="lightblue",
                  font=('Arial', 10, 'bold')).grid(row=row, column=1, pady=20)

    def select_image(self):
        self.image_path.set(filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png")]))

    def select_output(self):
        self.output_path.set(
            filedialog.asksaveasfilename(defaultextension=".jpg", filetypes=[("JPEG", "*.jpg"), ("PNG", "*.png")]))

    def select_stego(self):
        self.stego_path.set(filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png")]))

    def hide_text(self):
        img_path = self.image_path.get()
        text = self.text_to_hide.get("1.0", tk.END).strip()
        output = self.output_path.get()

        if not img_path or not text or not output:
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                img = Image.open(img_path)
                exif_raw = img.info.get('exif')
                if exif_raw:
                    exif_dict = piexif.load(exif_raw)
                else:
                    exif_dict = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}, "thumbnail": None}

                exif_dict["Exif"][0x9286] = text.encode('utf-8')
                exif_bytes = piexif.dump(exif_dict)
                img.save(output, exif=exif_bytes)
                self.root.after(0, lambda: messagebox.showinfo("Erfolg", f"Text versteckt in {output}"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Fehler", str(e)))

        threading.Thread(target=run).start()

    def reveal_text(self):
        img_path = self.stego_path.get()

        if not img_path:
            messagebox.showerror("Fehler", "Bitte Bild auswählen")
            return

        def run():
            try:
                img = Image.open(img_path)
                exif_raw = img.info.get('exif')
                if not exif_raw:
                    self.root.after(0, lambda: messagebox.showinfo("Ergebnis", "Keine EXIF Daten"))
                    return

                exif_dict = piexif.load(exif_raw)
                if 0x9286 in exif_dict["Exif"]:
                    secret = exif_dict["Exif"][0x9286].decode('utf-8')
                    self.root.after(0, lambda: self.revealed_text.delete("1.0", tk.END))
                    self.root.after(0, lambda: self.revealed_text.insert("1.0", secret))
                else:
                    self.root.after(0, lambda: messagebox.showinfo("Ergebnis", "Keine Nachricht gefunden"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Fehler", str(e)))

        threading.Thread(target=run).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = ExifStegoGUI(root)
    root.mainloop()