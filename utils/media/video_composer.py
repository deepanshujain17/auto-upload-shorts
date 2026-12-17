from moviepy.video.VideoClip import ImageClip
from moviepy.video.compositing.CompositeVideoClip import CompositeVideoClip
from moviepy.audio.AudioClip import CompositeAudioClip
from settings import VideoSettings
from settings.presentation import LandscapeCard
from utils.media.landscape_fit import LandscapeFitError

class VideoComposer:
    """Handles video composition and rendering."""

    @staticmethod
    def create_composite_video(bg_clip: ImageClip,
                               overlay_clip: ImageClip,
                               combined_audio: CompositeAudioClip,
                               duration: float) -> CompositeVideoClip:
        """Create composite video with background and overlay."""

        # Configure video clips
        bg_clip = bg_clip.with_duration(duration).with_fps(VideoSettings.FPS)
        overlay_clip = (overlay_clip
                        .with_duration(duration)
                        .resized(height=VideoSettings.IMAGE_HEIGHT)
                        .with_position(("center", bg_clip.h // 2 - VideoSettings.IMAGE_VERTICAL_OFFSET)))

        # Combine everything
        final = CompositeVideoClip([bg_clip, overlay_clip]).with_audio(combined_audio).with_duration(duration)

        return final

    @staticmethod
    def create_landscape_video(bg_clip,
                               overlay_clip,
                               combined_audio,
                               duration: float) -> CompositeVideoClip:
        """Place a 1760×820 card on the 1920×1080 frame without resizing it."""
        if (overlay_clip.w, overlay_clip.h) != (
            LandscapeCard.CARD_WIDTH,
            LandscapeCard.CARD_HEIGHT,
        ):
            raise LandscapeFitError("card does not fit the landscape poster")

        if (bg_clip.w, bg_clip.h) != (
            LandscapeCard.FRAME_WIDTH,
            LandscapeCard.FRAME_HEIGHT,
        ):
            raise LandscapeFitError(
                f"background clip is {bg_clip.w}×{bg_clip.h}, expected "
                f"{LandscapeCard.FRAME_WIDTH}×{LandscapeCard.FRAME_HEIGHT}"
            )

        slot = (LandscapeCard.CARD_X, LandscapeCard.CARD_Y)
        # with_position stores pos on a copy. The caller still holds this
        # overlay, and placement is read from overlay.pos(t).
        positioned = overlay_clip.with_position(slot)
        overlay_clip.pos = positioned.pos

        bg_clip = bg_clip.with_duration(duration).with_fps(VideoSettings.FPS)
        overlay_clip = positioned.with_duration(duration).with_fps(VideoSettings.FPS)

        return (
            CompositeVideoClip(
                [bg_clip, overlay_clip],
                size=(LandscapeCard.FRAME_WIDTH, LandscapeCard.FRAME_HEIGHT),
            )
            .with_audio(combined_audio)
            .with_duration(duration)
        )
