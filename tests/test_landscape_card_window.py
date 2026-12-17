import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from selenium.webdriver.chrome.options import Options

from utils.web.browser_utils import render_card_to_image


def _render(html_file: str, output_image: str, **kwargs) -> dict:
    """Call render_card_to_image and record the Chrome window it requests."""
    recorded = {}

    def fake_options(*, width, height, user_data_dir, force_scale_1):
        recorded["width"] = width
        recorded["height"] = height
        recorded["force_scale_1"] = force_scale_1
        return Options()

    with (
        patch("utils.web.browser_utils.build_chrome_options", side_effect=fake_options),
        patch("utils.web.browser_utils.get_chrome_driver_manager") as manager,
        patch("utils.web.browser_utils.webdriver.Chrome"),
        patch("utils.web.browser_utils.sleep"),
    ):
        manager.return_value.install.return_value = "/tmp/chromedriver"
        render_card_to_image(html_file, output_image, **kwargs)
    return recorded


class LandscapeCardWindowTest(unittest.TestCase):
    def test_landscape_window_is_passed_through_and_shorts_stay_820(self):
        with TemporaryDirectory() as tmp:
            html_file = str(Path(tmp) / "card.html")
            Path(html_file).write_text("<html></html>", encoding="utf-8")
            output_image = str(Path(tmp) / "card.png")

            landscape = _render(
                html_file,
                output_image,
                element_css=".card",
                force_scale_1=True,
                window_width=1760,
                window_height=820,
            )
            short = _render(html_file, output_image)

        self.assertEqual((landscape["width"], landscape["height"]), (1760, 820))
        self.assertTrue(landscape["force_scale_1"])
        self.assertEqual((short["width"], short["height"]), (820, 820))
        self.assertFalse(short["force_scale_1"])


if __name__ == "__main__":
    unittest.main()
