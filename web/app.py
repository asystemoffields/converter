#!/usr/bin/env python3
"""heic2img web — a local browser frontend for converting Apple HEIC/HEIF to JPEG/PNG.

Run this file. It starts a small web server that is reachable ONLY from this
computer (bound to 127.0.0.1), and opens the page in your browser. Drag HEIC
photos in, choose a format and size, convert, and the results download
automatically. Nothing is uploaded to the internet and no files are kept on disk.
"""
import io
import os
import socket
import sys
import threading
import unicodedata
import webbrowser
import zipfile
from pathlib import Path

from flask import Flask, Response, request, send_file, abort
from PIL import Image, ImageOps
import pillow_heif

pillow_heif.register_heif_opener()

def resource_dir():
    """Folder that holds index.html — the PyInstaller bundle dir when frozen."""
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return Path(__file__).resolve().parent


APP_DIR = resource_dir()
app = Flask(__name__, static_folder=None)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024 * 1024  # 2 GB per request

HEIC_SUFFIXES = {".heic", ".heif", ".heics", ".hif"}
RESAMPLE = {
    "lanczos": Image.LANCZOS,
    "bicubic": Image.BICUBIC,
    "bilinear": Image.BILINEAR,
    "nearest": Image.NEAREST,
}


def _int(form, key):
    """Parse a positive int from the form, or None if missing/blank/invalid."""
    raw = (form.get(key) or "").strip()
    if not raw:
        return None
    try:
        v = int(float(raw))
        return v if v > 0 else None
    except ValueError:
        return None


def compute_size(ow, oh, p):
    """Return the (w, h) to resize to, or None to keep the original size.

    p is a dict of resize parameters parsed from the request form.
    """
    mode = p.get("mode") or "none"
    if mode == "none":
        return None

    no_upscale = p.get("no_upscale", False)
    width, height, longest, percent = p.get("width"), p.get("height"), p.get("longest"), p.get("percent")
    scale = None
    target = None

    if mode == "percent":
        if not percent:
            return None
        scale = percent / 100.0
    elif mode == "fit":
        if not (width and height):
            return None
        scale = min(width / ow, height / oh)
    elif mode == "longest":
        if not longest:
            return None
        scale = longest / max(ow, oh)
    elif mode == "width":
        if not width:
            return None
        scale = width / ow
    elif mode == "height":
        if not height:
            return None
        scale = height / oh
    elif mode == "exact":
        if not (width and height):
            return None
        if p.get("keep_aspect", True):
            scale = min(width / ow, height / oh)
        else:
            target = [int(width), int(height)]
            if no_upscale:
                target = [min(target[0], ow), min(target[1], oh)]
    else:
        return None

    if target is None:
        if scale is None:
            return None
        if no_upscale and scale > 1:
            scale = 1.0
        target = [max(1, round(ow * scale)), max(1, round(oh * scale))]

    target = (target[0], target[1])
    return None if target == (ow, oh) else target


def convert_one(data, stem, fmt, quality, png_level, resize, resample, strip):
    """Convert one image's bytes into a list of (filename, bytes) outputs."""
    outputs = []
    with Image.open(io.BytesIO(data)) as im:
        im = ImageOps.exif_transpose(im)  # bake in rotation so output is upright
        exif = None if strip else im.info.get("exif")
        icc = None if strip else im.info.get("icc_profile")

        size = compute_size(im.width, im.height, resize)
        if size:
            im = im.resize(size, RESAMPLE.get(resample, Image.LANCZOS))

        targets = {"jpg": ["jpg"], "png": ["png"], "both": ["jpg", "png"]}[fmt]
        for ext in targets:
            buf = io.BytesIO()
            if ext == "jpg":
                out = im.convert("RGB")  # JPEG has no alpha channel
                kw = {"quality": quality, "optimize": True}
                if exif:
                    kw["exif"] = exif
                if icc:
                    kw["icc_profile"] = icc
                out.save(buf, "JPEG", **kw)
            else:
                out = im if im.mode in ("RGB", "RGBA", "L", "LA") else im.convert("RGBA")
                kw = {"optimize": True, "compress_level": png_level}
                if icc:
                    kw["icc_profile"] = icc
                out.save(buf, "PNG", **kw)
            outputs.append((f"{stem}.{ext}", buf.getvalue()))
    return outputs


@app.route("/")
def index():
    return send_file(APP_DIR / "index.html")


@app.route("/convert", methods=["POST"])
def convert():
    files = request.files.getlist("files")
    if not files:
        abort(400, "No files were uploaded.")

    fmt = request.form.get("format", "jpg")
    if fmt not in ("jpg", "png", "both"):
        fmt = "jpg"
    quality = max(1, min(100, _int(request.form, "quality") or 92))
    png_level = request.form.get("png_level", "6")
    png_level = max(0, min(9, int(png_level) if png_level.isdigit() else 6))
    resample = request.form.get("resample", "lanczos")
    strip = request.form.get("strip") == "on"

    resize = {
        "mode": request.form.get("resize_mode", "none"),
        "width": _int(request.form, "width"),
        "height": _int(request.form, "height"),
        "longest": _int(request.form, "longest"),
        "percent": _int(request.form, "percent"),
        "keep_aspect": request.form.get("keep_aspect", "on") == "on",
        "no_upscale": request.form.get("no_upscale") == "on",
    }

    results, errors = [], []
    for index, f in enumerate(files):
        name = f.filename or "image"
        stem = Path(name).stem or "image"
        try:
            results.extend(convert_one(
                f.read(), stem, fmt, quality, png_level, resize, resample, strip))
        except Exception as e:  # noqa: BLE001 - report per-file and keep going
            errors.append((index, f"{name}: {e}"))

    report = "\n".join(message for _, message in errors)
    if not results:
        return Response("Could not convert any files.\n" + report, status=422, mimetype="text/plain")

    if len(results) == 1 and not errors:
        fn, blob = results[0]
        mt = "image/jpeg" if fn.lower().endswith(".jpg") else "image/png"
        return send_file(io.BytesIO(blob), mimetype=mt,
                         as_attachment=True, download_name=fn)

    # Reserve real names as well as generated ones, including on filesystems
    # where names differing only in case or Unicode normalization collide.
    def key(name):
        return unicodedata.normalize("NFC", name).casefold()

    zbuf = io.BytesIO()
    reserved = {key(name) for name, _ in results}
    used = set()
    next_suffix = {}
    with zipfile.ZipFile(zbuf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, blob in results:
            original = key(name)
            if original in used:
                path = Path(name)
                i = next_suffix.get(original, 1)
                while True:
                    name = f"{path.stem} ({i}){path.suffix}"
                    i += 1
                    if key(name) not in reserved and key(name) not in used:
                        break
                next_suffix[original] = i
            used.add(key(name))
            z.writestr(name, blob)
        if errors:
            z.writestr("errors.txt", report + "\n")
    zbuf.seek(0)
    response = send_file(zbuf, mimetype="application/zip", as_attachment=True,
                         download_name="converted_images.zip")
    if errors:
        # The client already knows the filenames. Keep the headers small and numeric.
        response.headers["X-Failed-Count"] = str(len(errors))
        response.headers["X-Failed-Indices"] = ",".join(str(i) for i, _ in errors[:3])
    return response


def find_port(candidates=(8765, 8766, 8767, 8000, 0)):
    env = os.environ.get("HEIC2IMG_PORT")
    if env and env.isdigit():
        return int(env)
    for port in candidates:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.bind(("127.0.0.1", port))
            chosen = s.getsockname()[1]
            s.close()
            return chosen
        except OSError:
            s.close()
    return 8765


def main():
    port = find_port()
    url = f"http://127.0.0.1:{port}/"
    if os.environ.get("HEIC2IMG_NO_BROWSER") != "1":
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    print(f"\n  heic2img web is running at {url}")
    print("  Your browser should open automatically.")
    print("  Keep this window open while you use it; close it (or Ctrl+C) to stop.\n")
    app.run(host="127.0.0.1", port=port, debug=False)


if __name__ == "__main__":
    main()
