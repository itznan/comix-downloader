import sys
from unittest.mock import patch

import comix_downloader


def test_sync_command_does_not_apply_search_limit_by_default(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["main.py", "sync"])

    with patch.object(comix_downloader.ComixDownloader, "sync_library") as sync_library:
        comix_downloader.main()

    assert sync_library.call_args.kwargs["limit"] is None


def test_sync_command_passes_explicit_limit(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["main.py", "sync", "--limit", "25"])

    with patch.object(comix_downloader.ComixDownloader, "sync_library") as sync_library:
        comix_downloader.main()

    assert sync_library.call_args.kwargs["limit"] == 25
