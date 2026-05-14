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

# 🕵️ Steganography Suite – Bilddaten sicher verstecken

**Eine Java-Kommandozeilenanwendung zum Einbetten und Extrahieren von geheimen Nachrichten in/aus PNG-Bildern.**

> 👤 **Autor:** Сафват Бурхонов (Safwat Burkhonov)  
> *Ehemaliger Journalist | Java-Entwickler (Backend, Cybersecurity)*  
> [GitHub](https://github.com/SafwatTj) | [LinkedIn](https://www.linkedin.com/in/safwat-burkhonov-java-developer/)

---

## 📌 Das Problem

Als Journalist in Zentralasien (Таджикистан) habe ich gesehen:  
**Normale verschlüsselte Kommunikation fällt auf.**  
Aber ein harmloses Urlaubsfoto? Das kontrolliert niemand.

**Steganografie** verbirgt Daten in Bildern, ohne dass das Bild verdächtig aussieht.  
Dieses Tool ist mein erster praktischer Schritt – für Journalisten, Aktivisten und Sicherheitsforscher.

---

## ✨ Funktionen

- ✅ Text in PNG-Bild **einbetten** (LSB-Methode – Least Significant Bit)
- ✅ Versteckten Text aus PNG **extrahieren**
- ✅ Einfache Bedienung über Kommandozeile
- 🚧 (geplant) Passwortschutz + AES-Verschlüsselung
- 🚧 (geplant) Unterstützung für JPG und BMP

---

## 🖥️ Verwendung

### Text verstecken (Encode)
```bash
java SteganographySuite --encode --input foto.png --message "Geheime Nachricht" --output foto_geheim.png
java SteganographySuite --decode --input foto_geheim.png
git clone https://github.com/SafwatTj/steganography-suite.git
cd steganography-suite
javac SteganographySuite.java
java SteganographySuite --help
🛠️ Technologien
Java (Pure Java, keine externen Libs für die Kernlogik)

Maven (für Build – demnächst)

JUnit (für Tests – in Arbeit)

📖 Hintergrund & Motivation – Сафват Бурхонов
Dieses Projekt ist Teil meines Übergangs vom Journalisten zum Java-Entwickler.

Was ich gelernt habe:

LSB-Steganografie (Bildverarbeitung auf Bitebene)

Bit-Manipulation in Java

Kommandozeilen-Parsing (ohne Framework)

Warum Java?
Weil es plattformunabhängig, stabil und sicher ist – genau das, was sensible Werkzeuge brauchen.

„Früher habe ich mit Worten investigiert. Heute schreibe ich Code, der Informationen schützt.“
– Сафват Бурхонов

🔮 Nächste Schritte
Verschlüsselung (AES) vor dem Einbetten

GUI mit JavaFX für einfachere Nutzung

Batch-Modus (mehrere Bilder auf einmal)

Erkennung von bereits vorhandenen versteckten Daten

🤝 Beiträge
Du bist Sicherheitsforscher:in oder Java-Entwickler:in?
Issues und Pull Requests sind willkommen.

📜 Lizenz
MIT – freie Nutzung für Bildungszwecke und legitime Sicherheitsanwendungen.
Bitte nutze dieses Tool verantwortungsvoll.

📬 Kontakt
GitHub: SafwatTj

LinkedIn: Safwat Burkhonov

Website: safwattj.github.io

Journalist → Entwickler. Ich baue Brücken zwischen Information und Code.

