from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.app.events.messages import on_message as module


def make_message(*, bot=False, guild=True, channel=None, content="hola", embeds=None):
    author = SimpleNamespace(bot=bot, name="Kevin")
    guild_obj = SimpleNamespace(name="Servidor") if guild else None
    if channel is None:
        channel = SimpleNamespace(name="general")
    return SimpleNamespace(
        author=author,
        guild=guild_obj,
        channel=channel,
        content=content,
        embeds=[] if embeds is None else embeds,
    )


@pytest.mark.asyncio
async def test_ignores_messages_from_bots(monkeypatch):
    info = Mock()
    monkeypatch.setattr(module.logger, "info", info)
    cog = module.OnMessage(client=object())

    await cog.on_message(make_message(bot=True))

    info.assert_not_called()


@pytest.mark.asyncio
async def test_ignores_direct_messages(monkeypatch):
    info = Mock()
    monkeypatch.setattr(module.logger, "info", info)
    cog = module.OnMessage(client=object())

    await cog.on_message(make_message(guild=False))

    info.assert_not_called()


@pytest.mark.asyncio
async def test_logs_plain_server_message(monkeypatch):
    info = Mock()
    monkeypatch.setattr(module.logger, "info", info)
    cog = module.OnMessage(client=object())

    await cog.on_message(make_message(content="mensaje de prueba"))

    info.assert_called_once_with(
        "Server: Servidor | Channel: #general | Author: Kevin | Message: mensaje de prueba"
    )


@pytest.mark.asyncio
async def test_uses_dm_fallback_when_channel_has_no_name(monkeypatch):
    info = Mock()
    monkeypatch.setattr(module.logger, "info", info)
    cog = module.OnMessage(client=object())
    message = make_message(channel=SimpleNamespace(), content="sin nombre")

    await cog.on_message(message)

    assert "Channel: #DM" in info.call_args.args[0]


@pytest.mark.asyncio
async def test_logs_all_embed_metadata(monkeypatch):
    info = Mock()
    monkeypatch.setattr(module.logger, "info", info)
    cog = module.OnMessage(client=object())
    timestamp = datetime(2026, 11, 30, tzinfo=timezone.utc)
    embed = SimpleNamespace(
        title="Título",
        description="Descripción",
        url="https://example.com",
        type="rich",
        author=SimpleNamespace(name="Autor", url="https://author.example"),
        fields=[SimpleNamespace(name="Campo", value="Valor")],
        footer=SimpleNamespace(text="Pie", icon_url="https://icon.example"),
        thumbnail=SimpleNamespace(url="https://thumb.example"),
        image=SimpleNamespace(url="https://image.example"),
        timestamp=timestamp,
    )

    await cog.on_message(make_message(embeds=[embed]))

    logged = info.call_args.args[0]
    for expected in (
        "Title: Título",
        "Description: Descripción",
        "URL: https://example.com",
        "Type: rich",
        "Author: Autor (https://author.example)",
        "Field: Campo = Valor",
        "Footer: Pie (https://icon.example)",
        "Thumbnail: https://thumb.example",
        "Image: https://image.example",
        f"Timestamp: {timestamp}",
    ):
        assert expected in logged


@pytest.mark.asyncio
async def test_logs_multiple_embeds_separated_by_double_pipe(monkeypatch):
    info = Mock()
    monkeypatch.setattr(module.logger, "info", info)
    cog = module.OnMessage(client=object())
    first = SimpleNamespace(
        title="Primero", description=None, url=None, type=None,
        author=None, fields=[], footer=None, thumbnail=None, image=None,
        timestamp=None,
    )
    second = SimpleNamespace(
        title="Segundo", description=None, url=None, type=None,
        author=None, fields=[], footer=None, thumbnail=None, image=None,
        timestamp=None,
    )

    await cog.on_message(make_message(embeds=[first, second]))

    logged = info.call_args.args[0]
    assert "Title: Primero || Title: Segundo" in logged


@pytest.mark.asyncio
async def test_empty_embed_produces_empty_embed_message(monkeypatch):
    info = Mock()
    monkeypatch.setattr(module.logger, "info", info)
    cog = module.OnMessage(client=object())
    empty = SimpleNamespace(
        title=None, description=None, url=None, type=None,
        author=None, fields=[], footer=None, thumbnail=None, image=None,
        timestamp=None,
    )

    await cog.on_message(make_message(embeds=[empty]))

    assert info.call_args.args[0].endswith("Message: ")
