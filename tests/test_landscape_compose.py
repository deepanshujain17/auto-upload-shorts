import unittest
from moviepy.audio.AudioClip import AudioArrayClip
from moviepy.video.VideoClip import ColorClip
import numpy as np
from utils.media.landscape_fit import LandscapeFitError
from utils.media.video_composer import VideoComposer

def _silence():
    return AudioArrayClip(np.zeros((2400, 2), dtype=np.float32), fps=24000)

class LandscapeComposeTest(unittest.TestCase):
    def test_overlay_is_placed_and_not_resized(self):
        bg = ColorClip(size=(1920, 1080), color=(185, 223, 246))
        overlay = ColorClip(size=(1760, 820), color=(255, 255, 255))
        clip = VideoComposer.create_landscape_video(bg, overlay, _silence(), 0.1)
        self.assertEqual((clip.w, clip.h), (1920, 1080))
        self.assertEqual((overlay.w, overlay.h), (1760, 820))
        self.assertEqual(tuple(overlay.pos(0)), (80, 160))
        clip.close()
        bg.close()
        overlay.close()

    def test_wrong_overlay_is_not_scaled_onto_the_frame(self):
        bg = ColorClip(size=(1920, 1080), color=(185, 223, 246))
        overlay = ColorClip(size=(3520, 1640), color=(255, 255, 255))
        with self.assertRaises(LandscapeFitError) as ctx:
            VideoComposer.create_landscape_video(bg, overlay, _silence(), 0.1)
        self.assertIn("card does not fit the landscape poster", str(ctx.exception))
        bg.close()
        overlay.close()

    def test_wrong_background_clip_is_rejected(self):
        bg = ColorClip(size=(1080, 1920), color=(0, 0, 0))
        overlay = ColorClip(size=(1760, 820), color=(255, 255, 255))
        with self.assertRaises(LandscapeFitError) as ctx:
            VideoComposer.create_landscape_video(bg, overlay, _silence(), 0.1)
        self.assertIn("1080", str(ctx.exception))
        self.assertIn("1920", str(ctx.exception))
        bg.close()
        overlay.close()

if __name__ == "__main__":
    unittest.main()
