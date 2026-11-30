import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from src.infrastructure.lavalink import connection


def test_connect_lavalink_skips_when_node_already_exists(monkeypatch):
    monkeypatch.setattr(connection.wavelink.Pool, "nodes", [object()])
    connect = AsyncMock()
    monkeypatch.setattr(connection.wavelink.Pool, "connect", connect)

    asyncio.run(connection.Lavalink.connect_lavalink(SimpleNamespace()))

    connect.assert_not_awaited()


def test_connect_lavalink_uses_configured_connection(monkeypatch):
    monkeypatch.setattr(connection.wavelink.Pool, "nodes", [])
    connect = AsyncMock()
    monkeypatch.setattr(connection.wavelink.Pool, "connect", connect)
    settings = SimpleNamespace(
        lavalink_host="localhost",
        lavalink_port="2333",
        lavalink_password=SimpleNamespace(get_secret_value=lambda: "secret"),
    )
    client = SimpleNamespace(settings=settings)

    asyncio.run(connection.Lavalink.connect_lavalink(client))

    connect.assert_awaited_once()
    node = connect.await_args.kwargs["nodes"][0]
    assert node.identifier == "main"
    assert node.uri == "http://localhost:2333"


def test_connect_lavalink_reraises_connection_error(monkeypatch):
    monkeypatch.setattr(connection.wavelink.Pool, "nodes", [])
    monkeypatch.setattr(
        connection.wavelink.Pool, "connect",
        AsyncMock(side_effect=RuntimeError("unavailable"))
    )
    settings = SimpleNamespace(
        lavalink_host="localhost", lavalink_port="2333",
        lavalink_password=SimpleNamespace(get_secret_value=lambda: "secret")
    )

    try:
        asyncio.run(connection.Lavalink.connect_lavalink(SimpleNamespace(settings=settings)))
        assert False, "Expected connection error"
    except RuntimeError as error:
        assert str(error) == "unavailable"
