import os
from typing import List, Optional
import httpx

from subfetch.core.models import SubtitleCandidate, VideoInfo, normalize_language
from subfetch.providers.base import BaseProvider


API_BASE_URL = "https://api.opensubtitles.com/api/v1"
DEFAULT_USER_AGENT = "subfetch v0.4.0"


class OpenSubtitlesProvider(BaseProvider):
    """Subtitle provider for OpenSubtitles.com REST API v3."""

    name = "opensubtitles"

    def __init__(self, api_key: Optional[str] = None, timeout: float = 15.0):
        self.api_key = api_key or os.environ.get("OPENSUBTITLES_API_KEY")
        self.timeout = timeout

    @property
    def is_available(self) -> bool:
        return bool(self.api_key)

    def _get_headers(self) -> dict:
        headers = {
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "application/json",
        }
        if self.api_key:
            headers["Api-Key"] = self.api_key
        return headers

    def _parse_results(
        self, data: list, video: VideoInfo, norm_lang: str = "en"
    ) -> List[SubtitleCandidate]:
        """Parse OpenSubtitles API response data into SubtitleCandidate list."""
        candidates: List[SubtitleCandidate] = []
        for item in data:
            attrs = item.get("attributes", {})
            files = attrs.get("files", [])
            file_id = files[0].get("file_id") if files else None
            if not file_id:
                continue

            feature = attrs.get("feature_details", {})
            release = attrs.get("release", "") or attrs.get("comments", "")
            uploader = attrs.get("uploader", {}).get("name", "")

            season = feature.get("season_number") if video.is_tv else None
            episode = feature.get("episode_number") if video.is_tv else None

            candidates.append(
                SubtitleCandidate(
                    provider=self.name,
                    id=str(item.get("id")),
                    title=feature.get("movie_name", video.title),
                    lang=normalize_language(attrs.get("language") or norm_lang) or norm_lang,
                    season=season,
                    episode=episode,
                    release_info=release,
                    translator=uploader,
                    fps=str(attrs.get("fps", "")),
                    downloads=int(attrs.get("download_count", 0)),
                    detail_url=attrs.get("url", ""),
                    extra_data={"file_id": file_id},
                )
            )
        return candidates

    def search(self, video: VideoInfo, lang: str = "en") -> List[SubtitleCandidate]:
        if not self.is_available:
            return []

        norm_lang = normalize_language(lang) or "en"
        try:
            with httpx.Client(headers=self._get_headers(), timeout=self.timeout) as client:
                # Strategy 1: Try moviehash for exact match (best sync)
                if video.file_hash:
                    candidates = self._search_by_hash(client, video, norm_lang)
                    if candidates:
                        return candidates

                # Strategy 2: Fallback to text-based search
                return self._search_by_text(client, video, norm_lang)
        except Exception:
            return []

    def _search_by_hash(
        self, client: httpx.Client, video: VideoInfo, norm_lang: str = "en"
    ) -> List[SubtitleCandidate]:
        """Search by moviehash for exact file match."""
        params = {
            "languages": norm_lang,
            "moviehash": video.file_hash,
        }
        try:
            res = client.get(f"{API_BASE_URL}/subtitles", params=params)
            if res.status_code != 200:
                return []
            data = res.json().get("data", [])
            return self._parse_results(data, video, norm_lang)
        except Exception:
            return []

    def _search_by_text(
        self, client: httpx.Client, video: VideoInfo, norm_lang: str = "en"
    ) -> List[SubtitleCandidate]:
        """Search by title, year, season, episode."""
        params = {
            "languages": norm_lang,
            "query": video.title,
        }
        if video.year and not video.is_tv:
            params["year"] = str(video.year)
        if video.is_tv:
            if video.season:
                params["season_number"] = str(video.season)
            if video.episode:
                params["episode_number"] = str(video.episode)

        try:
            res = client.get(f"{API_BASE_URL}/subtitles", params=params)
            if res.status_code != 200:
                return []
            data = res.json().get("data", [])
            return self._parse_results(data, video, norm_lang)
        except Exception:
            return []

    def download(self, candidate: SubtitleCandidate) -> bytes:
        if not self.is_available:
            raise RuntimeError("OpenSubtitles API key is required to download from OpenSubtitles.")

        file_id = candidate.extra_data.get("file_id")
        if not file_id:
            raise ValueError("No file_id found for OpenSubtitles candidate")

        with httpx.Client(headers=self._get_headers(), timeout=self.timeout) as client:
            # 1. Request download link
            dl_res = client.post(f"{API_BASE_URL}/download", json={"file_id": file_id})
            if dl_res.status_code == 406:
                raise RuntimeError("OpenSubtitles daily download quota exceeded. Please try again tomorrow.")
            if dl_res.status_code == 429:
                raise RuntimeError("OpenSubtitles rate limit exceeded. Please try again in a few minutes.")
            if dl_res.status_code != 200:
                raise RuntimeError(f"Failed to get download URL: HTTP {dl_res.status_code}")

            dl_url = dl_res.json().get("link")
            if not dl_url:
                raise RuntimeError("No download link in response")

            # 2. Download actual file
            file_res = client.get(dl_url)
            if file_res.status_code != 200:
                raise RuntimeError(f"Failed to download subtitle file: HTTP {file_res.status_code}")

            return file_res.content
