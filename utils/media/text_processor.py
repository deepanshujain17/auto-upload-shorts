import re
from typing import Dict
from utils.logging_utils import get_logger

logger = get_logger(__name__)


# TODO: content of the article is incomplete, update API or use article.url to scrape full / longer content
class TextProcessor:
    """Builds the plain text that is spoken for an article.

    Pauses are added by the TTS step (see AudioSettings.SENTENCE_PAUSE_S and
    END_PAUSE_S), so the text carries no SSML.
    """

    @staticmethod
    def clean_content(text: str) -> str:
        """Remove trailing pattern like '... [1234 chars]' from text."""
        return re.sub(r'\.\.\.\s*\[\d+\s+chars\]$', '', text.strip())

    @staticmethod
    def normalize_punctuation(text: str) -> str:
        """Collapse runs like '?!' or '...' to one mark so each gets one sentence pause.

        A ':' before a space becomes '.', since Polly paused a full second after
        it too; a ':' inside "10:30" is left alone. The Hindi full stop '।'
        becomes '.', which is where Kokoro pauses.
        """
        text = text.replace('।', '.')
        text = re.sub(r':(?=\s)', '.', text)
        return re.sub(r'([.!?])[.!?]+', r'\1', text)

    @classmethod
    def prepare_article_text(cls, article: Dict[str, str]) -> str:
        """Prepare the plain text to speak for an article."""

        # Extract and validate article components
        title = article.get('title', '').strip()
        description = article.get('description', '').strip()
        content = article.get('content', '').strip()

        if not any([title, description, content]):
            raise ValueError("Article must contain at least one of: title, description, or content")

        # Combine text parts
        text_parts = []
        if title:
            text_parts.append(title)
        if description:
            text_parts.append(description)
        if content:
            text_parts.append(cls.clean_content(content))

        final_text = cls.normalize_punctuation(". ".join(text_parts))
        logger.info(f"Generated text for audio: {final_text}")
        return final_text
