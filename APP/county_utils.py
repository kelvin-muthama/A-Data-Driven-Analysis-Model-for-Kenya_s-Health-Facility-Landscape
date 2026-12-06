"""Shared county-name helpers.

SHA facility files and the KNBS population file spell some counties
differently (e.g. MURANGA vs MURANG'A, TAITA-TAVETA vs TAITA TAVETA,
TRANS-NZOIA vs TRANS NZOIA). Joining on raw names silently drops those
counties, so every join should use ``normalize_county`` as its key.
"""
import re

import pandas as pd

_APOSTROPHES = re.compile(r"[\'’‘`]")
_SEPARATORS = re.compile(r"[-_/]+")


def normalize_county(value) -> str:
    """Return a canonical join key for a county label.

    Uppercases, drops apostrophes, turns hyphens/underscores into spaces and
    collapses whitespace, so "Murang'a" and "MURANGA" both map to "MURANGA"
    and "Taita-Taveta" and "TAITA TAVETA" both map to "TAITA TAVETA".
    """
    if value is None or pd.isna(value):
        return ""
    text = _APOSTROPHES.sub("", str(value).upper())
    text = _SEPARATORS.sub(" ", text)
    return " ".join(text.split())


_KEPH_DIGIT = re.compile(r"(\d)")


def keph_number(value):
    """Return the numeric KEPH level (1-6) from labels like 'LEVEL 3A', or None.

    Sub-levels (3A, 3B, 4B, 6A, 6B) collapse to their parent level.
    """
    if value is None or pd.isna(value):
        return None
    match = _KEPH_DIGIT.search(str(value))
    return int(match.group(1)) if match else None


def keph_label(value) -> str:
    """Return 'Level N' for a raw KEPH value, or 'Unknown' if unparseable."""
    number = keph_number(value)
    return f"Level {number}" if number else "Unknown"
