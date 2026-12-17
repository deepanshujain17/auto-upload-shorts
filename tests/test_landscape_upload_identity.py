import hashlib
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from settings import news_settings
from utils.idempotency_store import make_upload_key
from utils.metadata.metadata_utils import generate_video_description
from services.shorts_uploader import upload_youtube_shorts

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


class UploadFormatPayloadTest(unittest.IsolatedAsyncioTestCase):
    async def test_omitted_format_and_landscape_send_their_own_key_and_description(self):
        self.assertEqual((news_settings.country, news_settings.language), ("in", "en"))
        article = {
            "url": "https://example.com/story",
            "title": "Parliament approves the budget",
            "description": "Lawmakers approved the annual budget.",
            "source": {"name": "Desk"},
        }
        short_key = hashlib.sha256(b"in::en::https://example.com/story").hexdigest()
        landscape_key = hashlib.sha256(
            b"in::en::landscape::https://example.com/story"
        ).hexdigest()

        upload = MagicMock(return_value="vid")
        playlist = MagicMock()
        was = AsyncMock(return_value=False)
        mark = AsyncMock()
        with (
            patch("services.shorts_uploader.upload_video", upload),
            patch("services.shorts_uploader.add_to_playlist", playlist),
            patch("services.shorts_uploader.was_uploaded", was),
            patch("services.shorts_uploader.mark_uploaded", mark),
        ):
            await upload_youtube_shorts(MagicMock(), "general", "/tmp/short.mp4", article)

        self.assertEqual(mark.await_args.kwargs["key"], short_key)
        self.assertIn("#shorts", upload.call_args.args[3])

        upload.reset_mock()
        mark.reset_mock()
        with (
            patch("services.shorts_uploader.upload_video", upload),
            patch("services.shorts_uploader.add_to_playlist", playlist),
            patch("services.shorts_uploader.was_uploaded", was),
            patch("services.shorts_uploader.mark_uploaded", mark),
        ):
            await upload_youtube_shorts(
                MagicMock(),
                "general",
                "/tmp/land.mp4",
                article,
                video_format="landscape",
            )

        self.assertEqual(mark.await_args.kwargs["key"], landscape_key)
        self.assertNotIn("#shorts", upload.call_args.args[3])

if __name__ == "__main__":
    unittest.main()
