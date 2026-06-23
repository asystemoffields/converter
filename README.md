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

## Prebuilt Windows .exe (no Python needed)

Ready-to-run executables are built by the **Build Windows EXE** GitHub Actions
workflow:
- **`HEIC-Converter.exe`** — the web app; double-click and it opens in your browser.
- **`heic2img.exe`** — the command-line converter.

Get them by pushing a `v*` tag (they're attached to the Release), or run the
workflow manually from the **Actions** tab and download the `windows-exe`
artifact. These bundle the HEIC decoder, so the target PC needs nothing installed.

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
