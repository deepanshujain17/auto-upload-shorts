import os

from settings import HTMLSettings


class VideoSettings:
    IMAGE_HEIGHT = 800
    IMAGE_VERTICAL_OFFSET = 300
    VIDEO_CODEC = "libx264"
    AUDIO_CODEC = "aac"
    FPS = 24

class BrowserSettings:
    WINDOW_WIDTH = HTMLSettings.CARD_WIDTH
    WINDOW_HEIGHT = 820
    BROWSER_WAIT_TIME = 2  # seconds

class AudioSettings:
    SPEECH_VOLUME = 1.0
    BACKGROUND_MUSIC_VOLUME = 0.15

    # Kokoro-82M TTS (runs locally on CPU; set per language by settings.language)
    DEFAULT_VOICE_ID = "af_heart"
    DEFAULT_LANG = "en-us"
    SPEECH_SPEED = 1.0
    SENTENCE_PAUSE_S = 1.0   # silence after . ! ? (was <break time="1000ms"/>)
    END_PAUSE_S = 4.0        # silence after the last sentence
    TARGET_PEAK = 0.95       # peak level speech is scaled to

    # Model files: downloaded once, then reused (cached in GitHub Actions)
    KOKORO_MODEL_DIR = os.getenv("KOKORO_MODEL_DIR", "~/.cache/kokoro")
    KOKORO_RELEASE_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1"
    KOKORO_MODEL_FILE = "kokoro-v1.0.onnx"
    KOKORO_VOICES_FILE = "voices-v1.0.bin"

# Create a global instance
audio_settings = AudioSettings()
