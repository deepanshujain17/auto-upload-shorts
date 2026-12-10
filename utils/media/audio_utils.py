"""Text-to-speech with Kokoro-82M (ONNX), run locally on CPU.

The model files are downloaded once into AudioSettings.KOKORO_MODEL_DIR and
reused; in GitHub Actions that directory is kept between runs by actions/cache.
"""
import os
import tempfile
import threading
import time
import urllib.request

import numpy as np
from moviepy.audio.AudioClip import AudioArrayClip

from settings import audio_settings
from utils.logging_utils import get_logger

logger = get_logger(__name__)

_kokoro = None
_kokoro_lock = threading.Lock()


def _download(url: str, dest: str, max_attempts: int = 4) -> None:
    """Download url to dest atomically (a cut-off download never looks complete), retrying with backoff."""
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    delay = 5
    for attempt in range(1, max_attempts + 1):
        fd, tmp_path = tempfile.mkstemp(dir=os.path.dirname(dest), suffix=".part")
        os.close(fd)
        try:
            logger.info(f"⬇️ Downloading Kokoro file (attempt {attempt}/{max_attempts}): {url}")
            urllib.request.urlretrieve(url, tmp_path)
            os.replace(tmp_path, dest)
            return
        except Exception as e:
            if attempt == max_attempts:
                raise
            logger.warning(f"⚠️ Download failed ({e}); retrying in {delay}s")
            time.sleep(delay)
            delay *= 2
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)


def _model_paths() -> tuple[str, str]:
    """Return (model_path, voices_path), downloading any file that is missing."""
    model_dir = os.path.expanduser(audio_settings.KOKORO_MODEL_DIR)
    paths = []
    for file_name in (audio_settings.KOKORO_MODEL_FILE, audio_settings.KOKORO_VOICES_FILE):
        path = os.path.join(model_dir, file_name)
        if not os.path.exists(path):
            _download(f"{audio_settings.KOKORO_RELEASE_URL}/{file_name}", path)
        paths.append(path)
    return paths[0], paths[1]


def _get_kokoro():
    """Load the Kokoro model once per process; it is safe to share between threads."""
    global _kokoro
    with _kokoro_lock:
        if _kokoro is None:
            from kokoro_onnx import Kokoro

            model_path, voices_path = _model_paths()
            _kokoro = Kokoro(model_path, voices_path)
        return _kokoro


def convert_text_to_speech(
    text: str,
    voice_id: str = "af_heart",
    lang: str = "en-us",
    speed: float = 1.0,
) -> AudioArrayClip:
    """
    Generate speech for plain text with Kokoro.

    Pauses after sentences (audio_settings.SENTENCE_PAUSE_S) and at the end
    (audio_settings.END_PAUSE_S) replace the SSML <break> tags used with Polly.

    Args:
        text: Plain text to speak (no SSML).
        voice_id: Kokoro voice, e.g. "af_heart" (English) or "hf_alpha" (Hindi).
        lang: espeak language code, e.g. "en-us" or "hi".
        speed: Speaking speed, 0.5 to 2.0.

    Returns:
        AudioArrayClip: Mono speech audio.

    Raises:
        RuntimeError: If audio generation fails.
    """
    try:
        kokoro = _get_kokoro()
        logger.info(f"🎙️ Generating speech: voice={voice_id} lang={lang} chars={len(text)}")
        samples, sample_rate = kokoro.create(
            text,
            voice=voice_id,
            speed=speed,
            lang=lang,
            sentence_pause=audio_settings.SENTENCE_PAUSE_S,
        )
    except Exception as e:
        raise RuntimeError(f"Error generating audio: {e}") from e

    samples = np.asarray(samples, dtype=np.float32)

    # Bring speech to a steady loudness (Polly used prosody volume="loud")
    peak = float(np.abs(samples).max()) if samples.size else 0.0
    if peak > 0:
        samples = samples * (audio_settings.TARGET_PEAK / peak)

    end_pause = np.zeros(int(audio_settings.END_PAUSE_S * sample_rate), dtype=np.float32)
    samples = np.concatenate([samples, end_pause])

    logger.info(f"🎙️ ✅ Speech generated: {len(samples) / sample_rate:.1f}s")
    return AudioArrayClip(samples.reshape(-1, 1), sample_rate)
