"""Providers module for subfetch."""
from subfetch.providers.base import BaseProvider
from subfetch.providers.embedded import EmbeddedSubtitleProvider
from subfetch.providers.turkcealtyazi import TurkceAltyaziProvider
from subfetch.providers.subliminal_provider import SubliminalProvider
from subfetch.providers.opensubtitles import OpenSubtitlesProvider

__all__ = [
    "BaseProvider",
    "EmbeddedSubtitleProvider",
    "TurkceAltyaziProvider",
    "SubliminalProvider",
    "OpenSubtitlesProvider",
]
