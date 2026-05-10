# Steganography Suite

**Professional steganography tool with 7 methods and German GUI**

![Version](https://img.shields.io/badge/version-1.0-blue)
![Python](https://img.shields.io/badge/python-3.10+-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## Features

- ✅ **PNG** – LSB in RGB (any file)
- ✅ **WAV** – LSB in samples (text/file)
- ✅ **JPEG** – steghide (DCT coefficients)
- ✅ **EXIF** – UserComment metadata
- ✅ **PDF** – embedded files
- ✅ **MP4** – LSB in video frames
- ✅ **Steganalysis** – Chi‑square / LSB distribution

## Screenshots

![Launcher](screenshots/launcher.png)
![PNG GUI](screenshots/png.png)

## Download

[Download EXE (Windows)](https://github.com/SafwatTj/steganography-suite/releases/download/v1.0/SteganographySuite.exe)

## Usage

1. Run `SteganographySuite.exe`
2. Click on desired method
3. Select files and press "Verstecken" (hide) or "Extrahieren" (extract)

## Build from source

```bash
git clone https://github.com/SafwatTj/steganography-suite.git
cd steganography-suite
pip install -r requirements.txt
python stego_all_in_one.py