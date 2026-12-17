import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

from PIL import Image
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options

from settings.presentation import LandscapeCard
from utils.media.landscape_fit import LandscapeFitError, assert_landscape_card
from utils.web.browser_utils import render_card_to_image
from utils.web.html_utils import create_landscape_html_card

# Page background in the landscape card HTML. A clipped card screenshot
# shows this gray where the white card was never painted.
_PAGE_GRAY = (249, 249, 249)


def _render(html_file: str, output_image: str, *, box=None, **kwargs) -> dict:
    """Call render_card_to_image and record the Chrome arguments it requests.

    A recorded window size does not show that the card fits the viewport.
    """
    recorded = {"cdp": [], "order": []}

    def fake_options(*, width, height, user_data_dir, force_scale_1):
        recorded["width"] = width
        recorded["height"] = height
        recorded["force_scale_1"] = force_scale_1
        return Options()

    def fake_chrome(*args, **kwargs):
        driver = MagicMock()

        def note_cdp(cmd, params):
            recorded["order"].append("cdp")
            recorded["cdp"].append((cmd, params))

        driver.execute_cdp_cmd.side_effect = note_cdp
        driver.get.side_effect = lambda *_args, **_kwargs: recorded["order"].append("get")
        driver.execute_script.return_value = box or {
            "bottom": 1,
            "right": 1,
            "innerWidth": 1760,
            "innerHeight": 820,
        }
        return driver

    with (
        patch("utils.web.browser_utils.build_chrome_options", side_effect=fake_options),
        patch("utils.web.browser_utils.get_chrome_driver_manager") as manager,
        patch("utils.web.browser_utils.webdriver.Chrome", side_effect=fake_chrome),
        patch("utils.web.browser_utils.sleep"),
    ):
        manager.return_value.install.return_value = "/tmp/chromedriver"
        render_card_to_image(html_file, output_image, **kwargs)
    return recorded


class LandscapeCardWindowTest(unittest.TestCase):
    def _html(self, tmp: str) -> tuple[str, str]:
        html_file = str(Path(tmp) / "card.html")
        Path(html_file).write_text("<html></html>", encoding="utf-8")
        return html_file, str(Path(tmp) / "card.png")

    def test_viewport_override_is_requested_and_shorts_stay_820(self):
        with TemporaryDirectory() as tmp:
            html_file, output_image = self._html(tmp)
            landscape = _render(
                html_file,
                output_image,
                element_css=".card",
                force_scale_1=True,
                window_width=1760,
                window_height=820,
            )
            short = _render(html_file, output_image)

        # Chrome can give this window a shorter viewport. The override is what
        # sets the layout size; the window arguments alone do not prove a fit.
        self.assertEqual(landscape["order"], ["cdp", "get"])
        self.assertEqual(
            landscape["cdp"],
            [
                (
                    "Emulation.setDeviceMetricsOverride",
                    {
                        "width": 1760,
                        "height": 820,
                        "deviceScaleFactor": 1,
                        "mobile": False,
                    },
                )
            ],
        )
        self.assertTrue(landscape["force_scale_1"])
        self.assertEqual(short["order"], ["cdp", "get"])
        self.assertEqual(
            short["cdp"],
            [
                (
                    "Emulation.setDeviceMetricsOverride",
                    {
                        "width": 820,
                        "height": 820,
                        "deviceScaleFactor": 1,
                        "mobile": False,
                    },
                )
            ],
        )
        self.assertEqual((short["width"], short["height"]), (820, 820))
        self.assertFalse(short["force_scale_1"])

    def test_card_outside_the_viewport_raises(self):
        with TemporaryDirectory() as tmp:
            html_file, output_image = self._html(tmp)
            with self.assertRaises(LandscapeFitError) as ctx:
                _render(
                    html_file,
                    output_image,
                    box={
                        "bottom": 820,
                        "right": 1760,
                        "innerWidth": 1760,
                        "innerHeight": 677,
                    },
                    element_css=".card",
                    force_scale_1=True,
                    window_width=1760,
                    window_height=820,
                )
        self.assertEqual(str(ctx.exception), "card does not fit the landscape poster")

    def test_real_chrome_paints_the_bottom_of_a_long_card(self):
        article = {
            "title": " ".join(["Headline"] * 40),
            "description": " ".join(["Details"] * 120),
            "publishedAt": "2026-12-17T12:00:00Z",
            "source": {"name": "Desk"},
            "image": "",
        }
        with TemporaryDirectory() as tmp:
            html_file = str(Path(tmp) / "card.html")
            output_image = str(Path(tmp) / "card.png")
            create_landscape_html_card(article, html_file)
            try:
                render_card_to_image(
                    html_file,
                    output_image,
                    element_css=".card",
                    force_scale_1=True,
                    window_width=LandscapeCard.CARD_WIDTH,
                    window_height=LandscapeCard.CARD_HEIGHT,
                )
            except WebDriverException as exc:
                self.skipTest(f"Chrome cannot start: {exc}")
            except OSError as exc:
                self.skipTest(f"Chrome cannot start: {exc}")
            except Exception as exc:
                text = f"{type(exc).__name__}: {exc}".lower()
                if any(
                    token in text
                    for token in ("chromedriver", "chrome", "session not created", "binary")
                ):
                    self.skipTest(f"Chrome cannot start: {exc}")
                raise

            assert_landscape_card(output_image)
            image = Image.open(output_image).convert("RGB")
            pixel = image.getpixel((image.size[0] // 2, image.size[1] - 10))
            self.assertNotEqual(pixel, _PAGE_GRAY)
            self.assertEqual(pixel, (255, 255, 255))


if __name__ == "__main__":
    unittest.main()
