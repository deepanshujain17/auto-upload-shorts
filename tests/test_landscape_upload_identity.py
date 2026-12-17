import hashlib
import unittest
from utils.idempotency_store import make_upload_key
from utils.metadata.metadata_utils import generate_video_description

class UploadIdentityTest(unittest.TestCase):
    def test_short_key_formula_is_unchanged(self):
        article = {"url": "https://example.com/story"}
        key = make_upload_key(article=article, country="in", language="en")
        expected = hashlib.sha256(b"in::en::https://example.com/story").hexdigest()
        self.assertEqual(key, expected)

    def test_short_key_fallback_without_url_is_unchanged(self):
        article = {"title": "Hello", "publishedAt": "2026-12-17T00:00:00Z"}
        key = make_upload_key(article=article, country="us", language="hi")
        expected = hashlib.sha256(b"us::hi::Hello::2026-12-17T00:00:00Z").hexdigest()
        self.assertEqual(key, expected)

    def test_landscape_key_is_separate(self):
        article = {"url": "https://example.com/story"}
        short = make_upload_key(article=article, country="in", language="en")
        landscape = make_upload_key(
            article=article, country="in", language="en", video_format="landscape"
        )
        expected = hashlib.sha256(
            b"in::en::landscape::https://example.com/story"
        ).hexdigest()
        self.assertEqual(landscape, expected)
        self.assertNotEqual(landscape, short)

    def test_shorts_tag_stays_on_the_short_and_leaves_the_landscape(self):
        article = {
            "description": "D",
            "url": "https://ex.com",
            "source": {"name": "Times"},
        }
        short = generate_video_description(article, ["News"])
        landscape = generate_video_description(
            article, ["News"], include_extra_hashtags=False
        )
        self.assertIn("#shorts", short)
        self.assertNotIn("#shorts", landscape)
        self.assertIn("#News", landscape)

if __name__ == "__main__":
    unittest.main()
