import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from src.app import client as client_module


def test_setup_hook_initializes_database_loads_cogs_and_connects(monkeypatch):
    events = []
    client = object.__new__(client_module.Client)
    client.db = SimpleNamespace(create_tables=AsyncMock(side_effect=lambda: events.append("db")))
    monkeypatch.setattr(client_module, "load_module", AsyncMock(side_effect=lambda _: events.append("cogs")))
    monkeypatch.setattr(client_module.Lavalink, "connect_lavalink", AsyncMock(side_effect=lambda _: events.append("lavalink")))

    asyncio.run(client.setup_hook())

    assert events == ["db", "cogs", "lavalink"]


def test_close_closes_database_even_if_discord_close_fails(monkeypatch):
    client = object.__new__(client_module.Client)
    client.db = SimpleNamespace(close=AsyncMock())
    async def failing_close(self):
        raise RuntimeError("discord close failed")
    monkeypatch.setattr(client_module.commands.Bot, "close", failing_close)

    try:
        asyncio.run(client.close())
        assert False, "Expected close error"
    except RuntimeError as error:
        assert str(error) == "discord close failed"
    client.db.close.assert_awaited_once()
