import os

# Базовая папка проекта
base = os.getcwd()

# Структура папок
folders = [
    "png_stego",
    "wav_stego",
    "jpeg_stego",
    "exif_stego",
    "pdf_stego",
    "video_stego",
    "steganalysis"
]

# Создаём папки
for folder in folders:
    os.makedirs(folder, exist_ok=True)
    print(f"✅ Создана папка: {folder}")

# Создаём минимальный main.py
with open("main.py", "w", encoding="utf-8") as f:
    f.write('''import tkinter as tk
from tkinter import messagebox
import subprocess
import os
import sys

class StegoSuiteLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("Steganography Suite")
        self.root.geometry("400x500")

        tk.Label(root, text="Выберите инструмент", font=('Arial', 14, 'bold')).pack(pady=10)

        tools = [
            ("1. PNG Steganography (LSB)", "png_stego/stego_png_gui.py"),
            ("2. WAV Audio Steganography", "wav_stego/wav_gui.py"),
            ("3. JPEG Steganography (steghide)", "jpeg_stego/stego_gui.py"),
            ("4. EXIF Metadata Steganography", "exif_stego/exif_gui.py"),
            ("5. PDF Steganography (Embedded)", "pdf_stego/pdf_stego_gui.py"),
            ("6. Video Steganography (MP4 LSB)", "video_stego/video_stego_optimized.py"),
            ("7. Steganalysis (Chi-square / LSB)", "steganalysis/steganalysis_gui.py"),
        ]

        for text, path in tools:
            btn = tk.Button(root, text=text, command=lambda p=path: self.run_script(p),
                          font=('Arial', 10), bg="lightblue", width=35, height=2)
            btn.pack(pady=5)

        tk.Button(root, text="Выход", command=root.quit, bg="lightcoral", width=20).pack(pady=20)

    def run_script(self, script_path):
        if not os.path.exists(script_path):
            messagebox.showerror("Ошибка", f"Скрипт не найден:\\n{script_path}")
            return
        try:
            subprocess.Popen([sys.executable, script_path])
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = StegoSuiteLauncher(root)
    root.mainloop()
''')
print("✅ Создан main.py")

# Создаём заглушки для GUI (потом заменишь на свои)
for folder in folders:
    with open(f"{folder}/stego_gui_stub.py", "w", encoding="utf-8") as f:
        f.write(f'''import tkinter as tk
from tkinter import messagebox

# Заглушка для {folder}
# Замени этот файл на свой рабочий GUI

def main():
    root = tk.Tk()
    root.title("{folder} (заглушка)")
    tk.Label(root, text="Замени этот файл на свой GUI").pack(pady=50)
    root.mainloop()

if __name__ == "__main__":
    main()
''')
    print(f"✅ Создана заглушка: {folder}/stego_gui_stub.py")

print("\\n✅ Готово! Теперь замени заглушки на свои GUI файлы.")
print("\\nСтруктура:")
print("├── main.py")
for folder in folders:
    print(f"├── {folder}/")
    print(f"│   └── (твой GUI)")