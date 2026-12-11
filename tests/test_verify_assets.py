import importlib.util
import tempfile
import unittest
import zipfile
from pathlib import Path

from PIL import Image

MODULE_PATH = Path(__file__).parents[1] / "scripts" / "verify_assets.py"
SPEC = importlib.util.spec_from_file_location("verify_assets", MODULE_PATH)
verify_assets = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify_assets)


class StaticAssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def image(self, name, size, color=(120, 80, 160, 255)):
        path = self.root / name
        Image.new("RGBA", size, color).save(path)
        return path

    def test_cover_accepts_correct_png(self):
        path = self.image("cover.png", (957, 1278))
        report = verify_assets.Report()
        verify_assets.verify_static("cover", path, report)
        self.assertEqual(report.failures, 0)

    def test_cover_rejects_wrong_dimensions(self):
        path = self.image("cover.png", (750, 1250))
        report = verify_assets.Report()
        verify_assets.verify_static("cover", path, report)
        self.assertGreater(report.failures, 0)

    def test_bubble_pendant_accepts_empty_forbidden_region(self):
        path = self.image("bubble.png", (480, 384), (0, 0, 0, 0))
        image = Image.open(path).convert("RGBA")
        for y in list(range(0, 96)) + list(range(312, 384)):
            image.putpixel((20, y), (180, 100, 200, 255))
        image.save(path)
        report = verify_assets.Report()
        verify_assets.verify_static("bubble-pendant", path, report)
        self.assertEqual(report.failures, 0)

    def test_bubble_pendant_rejects_pixel_in_forbidden_region(self):
        path = self.image("bubble.png", (480, 384), (0, 0, 0, 0))
        image = Image.open(path).convert("RGBA")
        image.putpixel((20, 100), (180, 100, 200, 255))
        image.putpixel((20, 20), (180, 100, 200, 255))
        image.save(path)
        report = verify_assets.Report()
        verify_assets.verify_static("bubble-pendant", path, report)
        self.assertGreater(report.failures, 0)


class SequenceAssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def archive(self, count=24, size=(957, 1278), prefix="frame-"):
        path = self.root / "frames.zip"
        with zipfile.ZipFile(path, "w") as archive:
            for index in range(1, count + 1):
                frame = self.root / f"frame-{index}.png"
                Image.new("RGB", size, (200, 30, 60)).save(frame)
                name = f"{index:05d}.png" if prefix == "frame-" else f"frame-{index:03d}.png"
                archive.write(frame, name)
        return path

    def test_sequence_accepts_24_continuous_frames(self):
        path = self.archive()
        report = verify_assets.Report()
        verify_assets.verify_sequence("cover-sequence", path, report)
        self.assertEqual(report.failures, 0)

    def test_sequence_rejects_nonstandard_names(self):
        path = self.archive(prefix="bad-")
        report = verify_assets.Report()
        verify_assets.verify_sequence("cover-sequence", path, report)
        self.assertGreater(report.failures, 0)

    def test_sequence_rejects_wrong_frame_size(self):
        path = self.archive(size=(480, 384))
        report = verify_assets.Report()
        verify_assets.verify_sequence("cover-sequence", path, report)
        self.assertGreater(report.failures, 0)


if __name__ == "__main__":
    unittest.main()
