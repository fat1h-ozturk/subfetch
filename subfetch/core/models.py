from dataclasses import dataclass, field
from pathlib import Path
import re
from typing import Optional, Dict, Any


# Common native and alias language names mapped to ISO 639-1 codes
LANGUAGE_ALIASES: Dict[str, str] = {
    "english": "en",
    "ingilizce": "en",
    "turkish": "tr",
    "türkçe": "tr",
    "turkce": "tr",
    "german": "de",
    "deutsch": "de",
    "almanca": "de",
    "french": "fr",
    "français": "fr",
    "francais": "fr",
    "fransızca": "fr",
    "spanish": "es",
    "español": "es",
    "espanol": "es",
    "ispanyolca": "es",
    "italian": "it",
    "italiano": "it",
    "portuguese": "pt",
    "português": "pt",
    "portugues": "pt",
    "russian": "ru",
    "русский": "ru",
    "arabic": "ar",
    "العربية": "ar",
    "japanese": "ja",
    "日本語": "ja",
    "korean": "ko",
    "한국어": "ko",
    "chinese": "zh",
    "中文": "zh",
    "dutch": "nl",
    "nederlands": "nl",
    "polish": "pl",
    "polski": "pl",
    "swedish": "sv",
    "svenska": "sv",
}

LANGUAGE_KEYWORDS: Dict[str, tuple] = {}
for _alias, _code in LANGUAGE_ALIASES.items():
    LANGUAGE_KEYWORDS[_code] = LANGUAGE_KEYWORDS.get(_code, ()) + (_alias,)


def normalize_language(lang: str) -> str:
    """Normalizes a language code or name to a 2-letter lowercase ISO 639-1 code where possible."""
    if not lang or not isinstance(lang, str):
        return ""

    cleaned = lang.strip().lower()
    if not cleaned:
        return ""

    if cleaned in LANGUAGE_ALIASES:
        return LANGUAGE_ALIASES[cleaned]

    try:
        from babelfish import Language

        bf_lang = None
        ietf_candidate = cleaned.replace("_", "-")
        try:
            bf_lang = Language.fromietf(ietf_candidate)
        except Exception:
            pass

        if bf_lang is None and len(cleaned) == 3:
            try:
                bf_lang = Language.fromalpha3b(cleaned)
            except Exception:
                pass

        if bf_lang is None:
            try:
                bf_lang = Language.fromname(cleaned)
            except Exception:
                pass

        if bf_lang is not None:
            alpha2 = getattr(bf_lang, "alpha2", None)
            if alpha2:
                return alpha2.lower()
            return bf_lang.alpha3.lower()
    except ImportError:
        pass

    base = re.split(r"[-_]", cleaned)[0]
    return base[:2]


def to_babelfish_language(lang: str):
    """Converts a language code or name to a babelfish.Language object."""
    from babelfish import Language

    normalized = normalize_language(lang) or "en"
    try:
        return Language.fromietf(normalized)
    except Exception:
        pass

    if len(normalized) == 3:
        try:
            return Language(normalized)
        except Exception:
            pass
        try:
            return Language.fromalpha3b(normalized)
        except Exception:
            pass

    return Language("eng")


def matches_language(track_lang: str, track_title: str, target_lang: str) -> bool:
    """Checks whether an embedded subtitle track matches the target language."""
    norm_target = normalize_language(target_lang)
    if not norm_target:
        return False

    # 1. Check track language metadata (ISO 639-1, ISO 639-2/3, etc.)
    if track_lang and track_lang.strip():
        if normalize_language(track_lang) == norm_target:
            return True

    # 2. Check track title against English name, native names, and ISO 639-2/3 codes
    title_lower = (track_title or "").strip().lower()
    if not title_lower:
        return False

    keywords = set(LANGUAGE_KEYWORDS.get(norm_target, ()))
    iso3_codes = set()
    try:
        bf_lang = to_babelfish_language(norm_target)
        if getattr(bf_lang, "name", None):
            keywords.add(bf_lang.name.lower())
        if getattr(bf_lang, "alpha3", None):
            iso3_codes.add(bf_lang.alpha3.lower())
        if getattr(bf_lang, "alpha3b", None):
            iso3_codes.add(bf_lang.alpha3b.lower())
    except Exception:
        pass

    for kw in keywords:
        if kw and kw in title_lower:
            return True

    for code in iso3_codes:
        if code and re.search(rf"\b{re.escape(code)}\b", title_lower):
            return True

    return False


@dataclass
class VideoInfo:
    filename: str
    title: str
    path: Optional[Path] = None
    year: Optional[int] = None
    season: Optional[int] = None
    episode: Optional[int] = None
    release_group: Optional[str] = None
    source: Optional[str] = None
    screen_size: Optional[str] = None
    video_codec: Optional[str] = None
    fps: Optional[float] = None
    duration: Optional[float] = None
    is_tv: bool = False
    file_hash: Optional[str] = None
    file_size: Optional[int] = None
    imdb_id: Optional[str] = None

    @property
    def display_name(self) -> str:
        if self.is_tv and self.season is not None and self.episode is not None:
            return f"{self.title} S{self.season:02d}E{self.episode:02d}"
        if self.year:
            return f"{self.title} ({self.year})"
        return self.title


@dataclass
class SubtitleCandidate:
    provider: str
    id: str
    title: str
    lang: str = "en"
    season: Optional[int] = None
    episode: Optional[int] = None
    release_info: str = ""
    translator: str = ""
    fps: str = ""
    downloads: int = 0
    detail_url: str = ""
    score: float = 0.0
    hash_matched: bool = False
    extra_data: Dict[str, Any] = field(default_factory=dict)

    @property
    def is_turkish(self) -> bool:
        return normalize_language(self.lang) == "tr"

    def matches_lang(self, target_lang: str) -> bool:
        return normalize_language(self.lang) == normalize_language(target_lang)
