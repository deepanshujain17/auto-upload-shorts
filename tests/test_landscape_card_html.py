import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from settings.presentation import HTMLSettings, LandscapeCard
from utils.web.html_utils import create_html_card, create_landscape_html_card

class LandscapeCardHtmlTest(unittest.TestCase):
    def _article(self, **extra):
        article = {
            "title": "Headline",
            "description": "Summary",
            "publishedAt": "2026-12-17T12:00:00Z",
            "source": {"name": "Desk"},
            "image": "https://example.com/p.jpg",
        }
        article.update(extra)
        return article

    def test_short_card_is_still_820_wide(self):
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "short.html")
            create_html_card(self._article(), path)
            html = Path(path).read_text(encoding="utf-8")
        self.assertIn("width: 820px", html)
        self.assertNotIn("1760px", html)

    def test_landscape_card_is_a_fixed_wide_box(self):
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "land.html")
            create_landscape_html_card(self._article(), path)
            html = Path(path).read_text(encoding="utf-8")
        self.assertIn(f"width: {LandscapeCard.CARD_WIDTH}px", html)
        self.assertIn(f"height: {LandscapeCard.CARD_HEIGHT}px", html)
        self.assertIn("overflow: hidden", html)
        self.assertIn(f"line-clamp: {LandscapeCard.TITLE_LINES}", html)
        self.assertIn(f"line-clamp: {LandscapeCard.DESC_LINES}", html)
        self.assertIn("object-fit: cover", html)
        self.assertIn("justify-content: center", html)
        self.assertNotIn("margin-top: auto", html)
        self.assertIn(HTMLSettings.FONT_FAMILY, html)
        self.assertIn("2026-12-17 17:30", html)
        self.assertIn("https://example.com/p.jpg", html)

    def test_long_markup_stays_inside_the_fixed_box(self):
        title = "<b>" + ("Word " * 80)
        description = "<i>" + ("sentence " * 200)
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "land.html")
            create_landscape_html_card(
                self._article(title=title, description=description, image=""),
                path,
            )
            html = Path(path).read_text(encoding="utf-8")
        self.assertIn(f"height: {LandscapeCard.CARD_HEIGHT}px", html)
        self.assertNotIn("<b>", html)
        self.assertNotIn("<i>", html)
        self.assertIn(LandscapeCard.PLACEHOLDER, html)
        self.assertNotIn("<img", html)

    def test_braces_stay_single_after_html_escape(self):
        with TemporaryDirectory() as tmp:
            path = str(Path(tmp) / "land.html")
            create_landscape_html_card(
                self._article(title="Cost {high}", description="a {b}"),
                path,
            )
            html = Path(path).read_text(encoding="utf-8")
        self.assertIn("Cost {high}", html)
        self.assertIn("a {b}", html)
        self.assertNotIn("Cost {{high}}", html)
        self.assertNotIn("a {{b}}", html)

if __name__ == "__main__":
    unittest.main()
