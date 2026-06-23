# heic2img — command line

Convert HEIC/HEIF to JPEG/PNG from a terminal, with full resize control.

## Setup
```bash
python3 -m venv venv
./venv/bin/pip install -r requirements.txt   # Windows: venv\Scripts\pip install -r requirements.txt
```

## Use
```bash
python convert.py photo.heic                 # -> photo.jpg
python convert.py *.heic --to both           # both .jpg and .png
python convert.py ~/Photos --recursive       # whole folder tree
python convert.py a.heic -o out/ --quality 95
```

### Resizing
```bash
python convert.py a.heic --resize percent --percent 50
python convert.py a.heic --resize fit     --width 1920 --height 1080
python convert.py a.heic --resize exact   --width 800 --height 600 --stretch
python convert.py a.heic --resize longest --longest 2048
python convert.py a.heic --resize width   --width 1280
```
Images are never upscaled unless you pass `--allow-upscale`.

Full flags: `python convert.py --help`
