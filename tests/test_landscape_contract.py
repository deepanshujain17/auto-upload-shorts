import unittest
from settings.paths import PathSettings
from settings.presentation import LandscapeCard

class LandscapeContractTest(unittest.TestCase):
    def test_slot_matches_the_spec(self):
        self.assertEqual(
            (LandscapeCard.FRAME_WIDTH, LandscapeCard.FRAME_HEIGHT), (1920, 1080)
        )
        self.assertEqual((LandscapeCard.CARD_X, LandscapeCard.CARD_Y), (80, 160))
        self.assertEqual((LandscapeCard.CARD_WIDTH, LandscapeCard.CARD_HEIGHT), (1760, 820))
        self.assertEqual(LandscapeCard.HEADER_HEIGHT, 140)
        self.assertEqual(LandscapeCard.FOOTER_Y, 1000)
        self.assertEqual(
            (LandscapeCard.IMAGE_WIDTH, LandscapeCard.IMAGE_HEIGHT), (680, 756)
        )
        self.assertEqual(LandscapeCard.TITLE_LINES, 3)
        self.assertEqual(LandscapeCard.DESC_LINES, 6)

    def test_landscape_paths(self):
        self.assertEqual(
            PathSettings.get_landscape_video("sports"),
            "output/landscape_with_overlay_sports.mp4",
        )
        self.assertEqual(
            PathSettings.get_landscape_overlay_image("sports"),
            "output/intermediate/news_card/card_sports_landscape.png",
        )
        self.assertEqual(
            PathSettings.get_landscape_html_output("sports"),
            "output/intermediate/html_card/temp_sports_landscape.html",
        )
        self.assertEqual(
            PathSettings.get_landscape_background(),
            "assets/images/bg_image_landscape.png",
        )

if __name__ == "__main__":
    unittest.main()
