# heic2img — web app

A small **local** web app to convert Apple HEIC/HEIF photos to JPEG or PNG, with
flexible resizing. It runs a server bound to `127.0.0.1` (reachable only from your
own computer), opens a page in your browser, and converts files in memory —
**nothing is uploaded to the internet and no files are written to disk on the server.**

## Run it

**Windows:** double-click **`start.bat`**. The first run installs everything
automatically (needs [Python 3](https://www.python.org/downloads/) with
"Add Python to PATH" checked). Your browser opens to the app.

**macOS / Linux:**
```bash
./start.sh
```

To stop: close the console window (Windows) or press `Ctrl+C` (macOS/Linux).

## Using it

1. Drag HEIC photos onto the page (or click to choose).
2. Pick **JPEG**, **PNG**, or **Both**.
3. Set the **JPEG quality** and any **resize** option you want.
4. Click **Convert**. A single successful output downloads directly. Multiple
   outputs come back in a ZIP with distinct names.
5. If only some inputs convert, the page shows the success count and names
   the first failed files. The ZIP contains the successful images and a full
   report in `errors.txt`. If every input fails, the page shows the error.

### Resize options (max flexibility)
- **Keep original size**
- **Scale by percent** (e.g. 50%)
- **Fit within a box** — largest size that fits W×H, aspect ratio preserved
- **Exact dimensions** — exact W×H, with an option to stretch/distort or keep aspect
- **Longest side** — cap the longest edge to N pixels
- **Width (auto height)** / **Height (auto width)**
- **Don't enlarge** guard to prevent upscaling
- Advanced: resampling filter (Lanczos/Bicubic/Bilinear/Nearest), PNG compression
  level, and an option to strip EXIF/GPS metadata.

Orientation and color profiles are preserved; EXIF is carried into JPEGs (unless
you choose to strip it).
