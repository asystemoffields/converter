#!/usr/bin/env python3
"""heic2img — convert Apple HEIC/HEIF images to JPEG and/or PNG, with resizing.

Examples:
  convert.py photo.heic                      # -> photo.jpg (beside the original)
  convert.py *.heic --to png                 # PNGs for every HEIC in the folder
  convert.py *.heic --to both                # both .jpg and .png
  convert.py ~/Photos --recursive            # walk a directory tree
  convert.py a.heic -o out/ --quality 95     # output folder + JPEG quality

Resizing (max flexibility):
  --resize percent  --percent 50             # half size
  --resize fit      --width 1920 --height 1080   # fit inside a box (keep aspect)
  --resize exact    --width 800 --height 600 [--stretch]   # exact box (optionally distort)
  --resize longest  --longest 2048           # longest side = 2048 px
  --resize width    --width 1280             # set width, height auto
  --resize height   --height 720             # set height, width auto
  (by default images are never upscaled; pass --allow-upscale to permit it)
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageOps
import pillow_heif

pillow_heif.register_heif_opener()

HEIC_SUFFIXES = {".heic", ".heif", ".heics", ".hif"}
RESAMPLE = {
    "lanczos": Image.LANCZOS, "bicubic": Image.BICUBIC,
    "bilinear": Image.BILINEAR, "nearest": Image.NEAREST,
}


def compute_size(ow, oh, a):
    """Return (w, h) to resize to, or None to keep the original size."""
    mode = a.resize
    if mode == "none":
        return None
    no_up = not a.allow_upscale
    scale, target = None, None

    if mode == "percent":
        if not a.percent:
            return None
        scale = a.percent / 100.0
    elif mode == "fit":
        if not (a.width and a.height):
            return None
        scale = min(a.width / ow, a.height / oh)
    elif mode == "longest":
        if not a.longest:
            return None
        scale = a.longest / max(ow, oh)
    elif mode == "width":
        if not a.width:
            return None
        scale = a.width / ow
    elif mode == "height":
        if not a.height:
            return None
        scale = a.height / oh
    elif mode == "exact":
        if not (a.width and a.height):
            return None
        if a.stretch:
            target = [int(a.width), int(a.height)]
            if no_up:
                target = [min(target[0], ow), min(target[1], oh)]
        else:
            scale = min(a.width / ow, a.height / oh)

    if target is None:
        if scale is None:
            return None
        if no_up and scale > 1:
            scale = 1.0
        target = [max(1, round(ow * scale)), max(1, round(oh * scale))]

    target = (target[0], target[1])
    return None if target == (ow, oh) else target


def targets_for(fmt):
    return {"jpg": ["jpg"], "png": ["png"], "both": ["jpg", "png"]}[fmt]


def convert_one(src, args):
    made, skipped = [], []
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        exif = None if args.strip else im.info.get("exif")
        icc = None if args.strip else im.info.get("icc_profile")

        size = compute_size(im.width, im.height, args)
        if size:
            im = im.resize(size, RESAMPLE[args.resample])

        for ext in targets_for(args.to):
            dest_dir = Path(args.out_dir).expanduser() if args.out_dir else src.parent
            dest_dir.mkdir(parents=True, exist_ok=True)
            dest = dest_dir / f"{src.stem}.{ext}"
            if dest.exists() and not args.overwrite:
                skipped.append(dest)
                continue
            if ext == "jpg":
                out = im.convert("RGB")
                kw = {"quality": args.quality, "optimize": True}
                if exif:
                    kw["exif"] = exif
                if icc:
                    kw["icc_profile"] = icc
                out.save(dest, "JPEG", **kw)
            else:
                out = im if im.mode in ("RGB", "RGBA", "L", "LA") else im.convert("RGBA")
                kw = {"optimize": True, "compress_level": args.png_level}
                if icc:
                    kw["icc_profile"] = icc
                out.save(dest, "PNG", **kw)
            made.append(dest)
    return made, skipped


def gather_inputs(paths, recursive):
    files = []
    for p in paths:
        path = Path(p).expanduser()
        if path.is_dir():
            it = path.rglob("*") if recursive else path.iterdir()
            files += [f for f in it if f.is_file() and f.suffix.lower() in HEIC_SUFFIXES]
        elif path.is_file():
            files.append(path)
        else:
            print(f"  ! skip (not found): {p}", file=sys.stderr)
    return sorted({f.resolve() for f in files})


def main():
    ap = argparse.ArgumentParser(
        prog="heic2img", description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="+", help="HEIC files and/or directories")
    ap.add_argument("--to", choices=["jpg", "png", "both"], default="jpg",
                    help="output format (default: jpg)")
    ap.add_argument("-o", "--out-dir", help="output directory (default: beside each source)")
    ap.add_argument("-q", "--quality", type=int, default=92, help="JPEG quality 1-100 (default: 92)")
    ap.add_argument("--png-level", type=int, default=6, help="PNG compression 0-9 (default: 6)")
    ap.add_argument("-r", "--recursive", action="store_true", help="recurse into directories")
    ap.add_argument("--overwrite", action="store_true", help="overwrite existing outputs")
    ap.add_argument("--strip", action="store_true", help="remove EXIF/GPS/metadata")
    # resize
    ap.add_argument("--resize", choices=["none", "percent", "fit", "exact", "longest", "width", "height"],
                    default="none", help="resize mode (default: none)")
    ap.add_argument("--percent", type=float, help="scale percent (with --resize percent)")
    ap.add_argument("--width", type=int, help="target width in px")
    ap.add_argument("--height", type=int, help="target height in px")
    ap.add_argument("--longest", type=int, help="longest-side length in px")
    ap.add_argument("--stretch", action="store_true",
                    help="with --resize exact: distort to fill exactly (default keeps aspect)")
    ap.add_argument("--allow-upscale", action="store_true", help="permit enlarging beyond original")
    ap.add_argument("--resample", choices=list(RESAMPLE), default="lanczos",
                    help="resampling filter (default: lanczos)")
    args = ap.parse_args()
    args.quality = max(1, min(100, args.quality))
    args.png_level = max(0, min(9, args.png_level))

    files = gather_inputs(args.inputs, args.recursive)
    if not files:
        print("No HEIC/HEIF files found.", file=sys.stderr)
        return 1

    made_n, skip_n, err = 0, 0, 0
    print(f"Converting {len(files)} file(s) -> {args.to} ...")
    for src in files:
        try:
            made, skipped = convert_one(src, args)
            for d in made:
                print(f"  ok   {d}")
            for d in skipped:
                print(f"  skip {d} (exists; use --overwrite)")
            made_n += len(made)
            skip_n += len(skipped)
        except Exception as e:  # noqa: BLE001
            print(f"  FAIL {src}: {e}", file=sys.stderr)
            err += 1
    print(f"\nDone: {made_n} written, {skip_n} skipped, {err} failed.")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
