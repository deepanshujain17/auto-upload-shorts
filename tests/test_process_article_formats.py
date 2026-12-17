import unittest
from unittest.mock import AsyncMock, patch
from main import process_article

class ProcessArticleFormatsTest(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.article = {"url": "https://example.com/story", "title": "T"}
        self.speech = object()

    async def test_one_speech_clip_feeds_both_formats(self):
        with patch("main.AudioComposer.generate_article_audio", new=AsyncMock(return_value=self.speech)) as speech, \
             patch("main.create_overlay_video_output", new=AsyncMock(return_value="short.mp4")) as short, \
             patch("main.create_landscape_video_output", new=AsyncMock(return_value="land.mp4")) as land, \
             patch("main.upload_youtube_shorts", new=AsyncMock(return_value="vid")) as upload:
            await process_article(object(), "sports", self.article, hashtag=None)
        speech.assert_awaited_once()
        short.assert_awaited_once_with("sports", self.article, speech_audio=self.speech)
        land.assert_awaited_once_with("sports", self.article, self.speech)
        self.assertEqual(upload.await_args_list[0].kwargs.get("video_format", "short"), "short")
        self.assertEqual(upload.await_args_list[1].kwargs["video_format"], "landscape")

    async def test_a_failed_short_still_uploads_the_landscape(self):
        with patch("main.AudioComposer.generate_article_audio", new=AsyncMock(return_value=self.speech)), \
             patch("main.create_overlay_video_output", new=AsyncMock(side_effect=RuntimeError("short"))), \
             patch("main.create_landscape_video_output", new=AsyncMock(return_value="land.mp4")), \
             patch("main.upload_youtube_shorts", new=AsyncMock(return_value="vid")) as upload:
            await process_article(object(), "sports", self.article)
        upload.assert_awaited_once()
        self.assertEqual(upload.await_args.kwargs["video_format"], "landscape")

    async def test_both_failures_raise(self):
        with patch("main.AudioComposer.generate_article_audio", new=AsyncMock(return_value=self.speech)), \
             patch("main.create_overlay_video_output", new=AsyncMock(side_effect=RuntimeError("short"))), \
             patch("main.create_landscape_video_output", new=AsyncMock(side_effect=RuntimeError("land"))), \
             patch("main.upload_youtube_shorts", new=AsyncMock()) as upload:
            with self.assertRaises(RuntimeError):
                await process_article(object(), "sports", self.article)
        upload.assert_not_awaited()

if __name__ == "__main__":
    unittest.main()
