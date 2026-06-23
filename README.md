# converter

Convert Apple **HEIC/HEIF** photos to **JPEG** or **PNG**, with flexible resizing.
Three ways to use it, all built on the same reliable decoder
([`pillow-heif`](https://pypi.org/project/pillow-heif/) + Pillow):

| | What it is | Best for |
|---|---|---|
| **[`web/`](web/)** | A local browser app (drag-drop, sliders, resize panel) | Most people — friendly point-and-click |
| **[`windows-dragdrop/`](windows-dragdrop/)** | Drag photos onto a `.bat` | Quick, no-frills Windows conversion |
| **[`cli/`](cli/)** | Command-line tool | Scripting and batch jobs |

Everything runs **entirely on your computer** — nothing is uploaded anywhere.
Originals are never modified; orientation and color profiles are preserved.

## Quick start (web app)

**Windows:** download/clone this repo, go into `web/`, double-click **`start.bat`**.
First run installs everything automatically — you only need
[Python 3](https://www.python.org/downloads/) (tick "Add Python to PATH").

**macOS / Linux:**
```bash
cd web && ./start.sh
```
Your browser opens to the app. Drag in HEIC photos, choose JPEG/PNG/Both, set a
size, and convert.

## Resize options

Percent · fit-within-a-box (keep aspect) · exact dimensions (keep or stretch) ·
longest-side · width-only · height-only · "don't enlarge" guard · choice of
resampling filter. Same options across the web app and CLI.

## Requirements

Python 3.8+. Dependencies install automatically via the launchers, or manually:
```bash
pip install -r web/requirements.txt   # or cli/requirements.txt
```

## License

[MIT](LICENSE)
