heic2img — drag-and-drop HEIC converter (Windows)
=================================================

ONE-TIME SETUP
--------------
1. Install Python 3 from https://www.python.org/downloads/
   (CHECK "Add Python to PATH" during install).
2. Double-click  setup.bat  and wait for "Done."

EVERYDAY USE
------------
* Select your .heic photos and DRAG them onto:
    - heic2img.bat .................... makes .jpg files
    - "Convert to PNG (drag here).bat" ... makes .png files
  New images appear next to the originals. Originals are never changed.

* For resizing and more, use a terminal:
    heic2img.bat photo.heic --to both --quality 95
    heic2img.bat *.heic --resize longest --longest 2048
    heic2img.bat "C:\Photos" --recursive --resize percent --percent 50
  Run  heic2img.bat --help  to see every option.

Prefer a point-and-click window with sliders? Use the "web" version instead.
