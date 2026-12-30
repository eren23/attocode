"""Shared fixtures for the search tests."""
import pytest


@pytest.fixture
def inline_trigram_build(monkeypatch):
    """Build the trigram index in the first search, as in a very large repository."""
    from attocode_intel.tools import search_tools

    monkeypatch.setattr(search_tools, '_SCAN_FILE_LIMIT', -1, raising=False)
