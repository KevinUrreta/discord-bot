import asyncio
from unittest.mock import Mock

from src.helpers import metadata


def test_metadata_extracts_youtube_fields(monkeypatch):
    class FakeYoutubeDL:
        def __init__(self, options): assert options["quiet"] is True
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def extract_info(self, url, download):
            assert url == "https://example.test/video"
            assert download is False
            return {"title": "Song", "view_count": 123, "thumbnail": "thumb"}

    monkeypatch.setattr(metadata.yt_dlp, "YoutubeDL", FakeYoutubeDL)
    result = asyncio.run(metadata.get_original_info(
        "https://example.test/video", Mock(artwork="artwork")
    ))
    assert result == {"title": "Song", "views": 123, "thumbnail": "thumb"}


def test_metadata_uses_fallbacks_when_extraction_returns_empty(monkeypatch):
    class FakeYoutubeDL:
        def __init__(self, options): pass
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def extract_info(self, url, download): return {}

    monkeypatch.setattr(metadata.yt_dlp, "YoutubeDL", FakeYoutubeDL)
    result = asyncio.run(metadata.get_original_info("url", Mock(artwork="cover")))
    assert result == {"title": "Unknown Title", "views": 0, "thumbnail": "cover"}


def test_metadata_handles_extractor_exception(monkeypatch):
    class FakeYoutubeDL:
        def __init__(self, options): pass
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def extract_info(self, url, download): raise RuntimeError("extract failed")

    monkeypatch.setattr(metadata.yt_dlp, "YoutubeDL", FakeYoutubeDL)
    result = asyncio.run(metadata.get_original_info("url", Mock(artwork=None)))
    assert result["title"] == "Unknown Title"
    assert result["views"] == 0
    assert result["thumbnail"] == "https://i.imgur.com/6X3Z1Qk.png"
