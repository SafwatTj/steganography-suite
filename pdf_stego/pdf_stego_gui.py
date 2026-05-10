import tkinter as tk
from tkinter import filedialog, messagebox
from PyPDF2 import PdfReader, PdfWriter
import os
import threading


class PDFStegoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Steganographie (Eingebettete Dateien)")
        self.root.geometry("550x450")

        self.cover_path = tk.StringVar()
        self.secret_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.stego_path = tk.StringVar()
        self.extract_path = tk.StringVar()

        self.create_widgets()

    def create_widgets(self):
        # === Verstecken ===
        hide_frame = tk.LabelFrame(self.root, text="Datei in PDF verstecken")
        hide_frame.pack(fill="x", padx=10, pady=5)

        row = 0
        tk.Label(hide_frame, text="PDF Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.cover_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Durchsuchen", command=self.select_cover).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Geheime Datei:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.secret_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Durchsuchen", command=self.select_secret).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(hide_frame, text="Ausgabe PDF:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(hide_frame, textvariable=self.output_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(hide_frame, text="Speichern", command=self.select_output).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Button(hide_frame, text="Verstecken", command=self.hide_file, bg="lightgreen",
                  font=('Arial', 10, 'bold')).grid(row=row, column=1, pady=10)

        # === Extrahieren ===
        extract_frame = tk.LabelFrame(self.root, text="Datei aus PDF extrahieren")
        extract_frame.pack(fill="x", padx=10, pady=5)

        row = 0
        tk.Label(extract_frame, text="PDF mit Geheimnis:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.stego_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(extract_frame, text="Durchsuchen", command=self.select_stego).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Label(extract_frame, text="Extrahieren als:").grid(row=row, column=0, sticky='w', padx=5, pady=5)
        tk.Entry(extract_frame, textvariable=self.extract_path, width=40).grid(row=row, column=1, padx=5, pady=5)
        tk.Button(extract_frame, text="Speichern", command=self.select_extract).grid(row=row, column=2, padx=5, pady=5)
        row += 1

        tk.Button(extract_frame, text="Extrahieren", command=self.extract_file, bg="lightblue",
                  font=('Arial', 10, 'bold')).grid(row=row, column=1, pady=10)

    def select_cover(self):
        self.cover_path.set(filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")]))

    def select_secret(self):
        self.secret_path.set(filedialog.askopenfilename())

    def select_output(self):
        self.output_path.set(filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")]))

    def select_stego(self):
        self.stego_path.set(filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")]))

    def select_extract(self):
        self.extract_path.set(filedialog.asksaveasfilename())

    def hide_file(self):
        cover = self.cover_path.get()
        secret = self.secret_path.get()
        output = self.output_path.get()

        if not cover or not secret or not output:
            messagebox.showerror("Fehler", "Bitte alle Felder ausfüllen")
            return

        def run():
            try:
                reader = PdfReader(cover)
                writer = PdfWriter()

                for page in reader.pages:
                    writer.add_page(page)

                with open(secret, 'rb') as f:
                    secret_data = f.read()

                writer.add_attachment(os.path.basename(secret), secret_data)

                with open(output, 'wb') as f:
                    writer.write(f)

                self.root.after(0, lambda: messagebox.showinfo("Erfolg", f"Datei versteckt in {output}"))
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
                reader = PdfReader(stego)

                if hasattr(reader, 'attachments') and reader.attachments:
                    for name, data in reader.attachments.items():
                        with open(output, 'wb') as f:
                            f.write(data)
                        self.root.after(0, lambda: messagebox.showinfo("Erfolg", f"Extrahiert nach {output}"))
                        return
                    self.root.after(0, lambda: messagebox.showerror("Fehler", "Keine Anhänge gefunden"))
                else:
                    self.root.after(0, lambda: messagebox.showerror("Fehler", "Keine eingebetteten Dateien"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Fehler", str(e)))

        threading.Thread(target=run).start()


if __name__ == "__main__":
    root = tk.Tk()
    app = PDFStegoGUI(root)
    root.mainloop()