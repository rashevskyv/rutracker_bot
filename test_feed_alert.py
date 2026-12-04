"""Feed outage alert: one message when the feed goes down, none while it stays down, one on recovery."""
from unittest.mock import AsyncMock

import pytest

import main


@pytest.mark.asyncio
async def test_alerts_once_per_outage(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "FEED_DOWN_FILE", str(tmp_path / "feed_down.txt"))
    error, admin = AsyncMock(), AsyncMock()
    monkeypatch.setattr(main, "send_error_to_telegram", error)
    monkeypatch.setattr(main, "send_message_to_admin", admin)

    await main.report_feed_state(None)  # healthy: silent
    await main.report_feed_state("HTTP 522")
    await main.report_feed_state("HTTP 522")  # still down: silent
    assert error.await_count == 1 and "HTTP 522" in error.await_args.args[0]
    assert admin.await_count == 0

    await main.report_feed_state(None)  # recovered
    await main.report_feed_state(None)
    assert admin.await_count == 1
