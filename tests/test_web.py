"""Exercise the browser controls, Flask endpoint and downloaded files together."""
from io import BytesIO
from pathlib import Path
import sys
from threading import Thread
import unittest
from zipfile import ZipFile

from PIL import Image
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web"))
from app import app


def photo(name, color="red"):
    stream = BytesIO()
    Image.new("RGB", (200, 100), color).save(stream, format="HEIF")
    return {"name": name, "mimeType": "image/heic", "buffer": stream.getvalue()}


class Conversion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        server = make_server("127.0.0.1", 0, app)
        cls.addClassCleanup(server.server_close)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join, 3)
        cls.addClassCleanup(server.shutdown)
        cls.url = f"http://127.0.0.1:{server.server_port}/"
        pw = sync_playwright().start()
        cls.addClassCleanup(pw.stop)
        cls.browser = pw.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page()
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(8000)
        self.page.goto(self.url)

    def download(self):
        with self.page.expect_download() as download:
            self.page.locator("#go").click()
        return download.value

    def test_exact_resize(self):
        self.page.locator("#picker").set_input_files(photo("one.heic"))
        self.page.select_option("#resizeMode", "exact")
        self.page.fill("#width", "80")
        self.page.fill("#height", "80")
        for checked, size in [(True, (80, 40)), (False, (80, 80))]:
            self.page.locator("#keepAspect").set_checked(checked)
            result = self.download()
            self.assertEqual(result.suggested_filename, "one.jpg")
            with Image.open(result.path()) as image:
                self.assertEqual(image.size, size)

    def test_partial_failure_includes_report_and_warning(self):
        self.page.locator("#picker").set_input_files([
            photo("good.heic"),
            {"name": "bad.heic", "mimeType": "image/heic", "buffer": b"incomplete"},
        ])
        result = self.download()
        with ZipFile(result.path()) as archive:
            self.assertIn("good.jpg", archive.namelist())
            self.assertIn(b"bad.heic", archive.read("errors.txt"))
        message = self.page.locator("#status.warn").inner_text()
        self.assertIn("1 of 2", message)
        self.assertIn("bad.heic", message)

    def test_generated_suffixes_and_case_variants(self):
        self.page.locator("#picker").set_input_files([
            photo("photo.heic"), photo("photo.heif", "blue"),
            photo("photo (1).heic", "green"), photo("PHOTO.heic", "yellow")
        ])
        with ZipFile(self.download().path()) as archive:
            names = [name.casefold() for name in archive.namelist()]
            self.assertEqual(len(names), 4)
            self.assertEqual(len(set(names)), 4)
            self.assertIn("photo (1).jpg", names)
            self.assertIsNone(archive.testzip())

    def test_all_inputs_invalid(self):
        with app.test_client() as client:
            result = client.post("/convert", data={"files": (BytesIO(b"bad"), "broken.heic")})
            self.assertEqual(result.status_code, 422)
            self.assertIn(b"broken.heic", result.data)


if __name__ == "__main__":
    unittest.main(verbosity=2)
