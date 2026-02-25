# Offline URL Cleaner

A lightweight, fully offline Windows desktop app that strips tracking and analytics parameters from URLs — and copies the result straight to your clipboard.

---

## Features

- Removes `utm_*` parameters (source, medium, campaign, term, content, id…)
- Removes common tracker IDs: `fbclid`, `gclid`, `msclkid`, `igshid`, `si`, `ref`, `ref_src`, `ref_url`, `mc_eid`, `mc_cid`, `yclid`, `dclid`, `_gl`, `feature`
- Preserves everything else — path, port, fragment, non-tracking query params
- Auto-copies the clean URL to clipboard on click
- 100% offline — zero network access, zero telemetry
- Dark mode UI

---

## Screenshots

![Offline URL Cleaner](img/skrinsut.PNG)

---

## Usage

### Option A — Executable (no Python needed)

Download `URLCleaner.exe` from the [Releases](../../releases) page and run it directly. No installation required.

### Option B — From source

**Requirements:** Python 3.10+

```bash
git clone https://github.com/Katyusha47/offline-url-cleaner.git

pip install -r requirements.txt
python main.py
```

---

## Build from source

```bash
pip install pyinstaller
pyinstaller --noconsole --onefile --icon=img/reimu.ico --add-data "img/reimu.ico;img" --name URLCleaner main.py
```

Output: `dist/URLCleaner.exe`

---

## Project structure

```
url-cleaner/
├── main.py            # Application source
├── requirements.txt   # Runtime dependencies
├── img/
│   └── reimu.ico      # App icon
└── .gitignore
```

---

## Dependencies

| Package       | Version | Purpose               |
| ------------- | ------- | --------------------- |
| customtkinter | 5.2.2   | Modern dark-mode GUI  |
| pyperclip     | 1.11.0  | Clipboard integration |

---

## License

Do whatever you want with it.
