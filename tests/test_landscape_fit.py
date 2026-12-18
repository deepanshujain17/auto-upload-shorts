import struct
import unittest
import zlib
from pathlib import Path
from tempfile import TemporaryDirectory
from settings.paths import PathSettings
from utils.media.landscape_fit import (
    LandscapeFitError,
    assert_landscape_background,
    assert_landscape_card,
)
from utils.web.browser_utils import build_chrome_options

def write_solid_png(path: str, width: int, height: int) -> None:
    raw = b"".join(b"\x00" + (b"\x7f" * width * 3) for _ in range(height))
    compressed = zlib.compress(raw, 9)
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", compressed) + chunk(b"IEND", b"")
    Path(path).write_bytes(png)

class LandscapeFitTest(unittest.TestCase):
    def test_exact_card_passes_and_retina_card_is_rejected(self):
        with TemporaryDirectory() as tmp:
            good = str(Path(tmp) / "card.png")
            bad = str(Path(tmp) / "retina.png")
            write_solid_png(good, 1760, 820)
            write_solid_png(bad, 3520, 1640)
            assert_landscape_card(good)
            with self.assertRaises(LandscapeFitError) as ctx:
                assert_landscape_card(bad)
        self.assertIn("card does not fit the landscape poster", str(ctx.exception))

    def test_vertical_poster_is_rejected_as_the_landscape_background(self):
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "bg_image_landscape.png")
            write_solid_png(path, 1080, 1920)
            with self.assertRaises(LandscapeFitError) as ctx:
                assert_landscape_background(path)
        message = str(ctx.exception)
        self.assertIn(path, message)
        self.assertIn("1080", message)
        self.assertIn("1920", message)
        self.assertIn("replacement", message.lower())
        self.assertIn(PathSettings.get_landscape_background(), message)

    def test_landscape_chrome_forces_scale_1_and_short_chrome_does_not(self):
        landscape = build_chrome_options(
            width=1760, height=820, user_data_dir="/tmp/land", force_scale_1=True
        )
        short = build_chrome_options(
            width=820, height=820, user_data_dir="/tmp/short", force_scale_1=False
        )
        land_args = " ".join(landscape.arguments)
        short_args = " ".join(short.arguments)
        self.assertIn("--force-device-scale-factor=1", land_args)
        self.assertIn("--window-size=1760,820", land_args)
        self.assertNotIn("force-device-scale-factor", short_args)
        self.assertIn("--window-size=820,820", short_args)

if __name__ == "__main__":
    unittest.main()
