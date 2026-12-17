"""Reject a landscape card or poster whose PNG size does not match the frame."""

import struct

from settings.paths import PathSettings
from settings.presentation import LandscapeCard

_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


class LandscapeFitError(Exception):
    """A landscape card or background PNG is the wrong pixel size."""


def png_size(path: str) -> tuple[int, int]:
    """Read width and height from the PNG IHDR chunk."""
    with open(path, "rb") as handle:
        signature = handle.read(8)
        if signature != _PNG_SIGNATURE:
            raise LandscapeFitError(f"{path} is not a PNG")
        length_bytes = handle.read(4)
        tag = handle.read(4)
        if len(length_bytes) != 4 or tag != b"IHDR":
            raise LandscapeFitError(f"{path} has no PNG IHDR")
        header = handle.read(8)
        if len(header) != 8:
            raise LandscapeFitError(f"{path} has a truncated PNG IHDR")
        width, height = struct.unpack(">II", header)
    return width, height


def assert_landscape_card(path: str) -> None:
    """Require the card PNG to be LandscapeCard.CARD_WIDTH by CARD_HEIGHT."""
    width, height = png_size(path)
    if (width, height) != (LandscapeCard.CARD_WIDTH, LandscapeCard.CARD_HEIGHT):
        raise LandscapeFitError("card does not fit the landscape poster")


def assert_landscape_background(path: str) -> None:
    """Require the poster PNG to be LandscapeCard.FRAME_WIDTH by FRAME_HEIGHT."""
    width, height = png_size(path)
    if (width, height) != (LandscapeCard.FRAME_WIDTH, LandscapeCard.FRAME_HEIGHT):
        expected = f"{LandscapeCard.FRAME_WIDTH}×{LandscapeCard.FRAME_HEIGHT}"
        raise LandscapeFitError(
            f"{path} is {width}×{height}, expected {expected}. "
            f"Provide a replacement image at {PathSettings.get_landscape_background()}."
        )
