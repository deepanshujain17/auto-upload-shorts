import unittest
from pathlib import Path
from settings.paths import PathSettings
from utils.media.landscape_fit import assert_landscape_background, png_size

class LandscapeBackgroundTest(unittest.TestCase):
    def test_committed_poster_is_1920x1080(self):
        path = PathSettings.get_landscape_background()
        assert_landscape_background(path)
        self.assertEqual(png_size(path), (1920, 1080))

    def test_source_keeps_header_copy_out_of_the_card_slot(self):
        html = Path("assets/images/bg_landscape_source.html").read_text(encoding="utf-8")
        self.assertIn("News of the hour", html)
        self.assertIn("BREAKING", html)
        self.assertIn("1920px", html)
        self.assertIn("1080px", html)
        self.assertIn("height: 140px", html)

if __name__ == "__main__":
    unittest.main()
