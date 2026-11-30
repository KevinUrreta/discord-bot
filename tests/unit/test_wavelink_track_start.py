import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import discord
import wavelink

from src.app.events.wavelink import on_wavelink_track_start as module
from src.app.events.wavelink.on_wavelink_track_start import OnWavelinkTracksStart


class FakeMessageable(discord.abc.Messageable):
    async def _get_channel(self):
        return self

    async def send(self, **kwargs):
        self.sent = kwargs


def make_track(*, extras=None):
    return SimpleNamespace(
        uri="https://example.test/track",
        length=125_000,
        extras=extras or {},
    )


def make_player(channel, *, guild=None, queue=None):
    return SimpleNamespace(
        home=channel,
        guild=guild or SimpleNamespace(id=123),
        queue=queue or SimpleNamespace(
            mode=wavelink.QueueMode.normal, loaded=None, count=2
        ),
        set_volume=AsyncMock(),
        autoplay=wavelink.AutoPlayMode.disabled,
    )


def test_ignores_missing_player():
    cog = OnWavelinkTracksStart(SimpleNamespace())

    asyncio.run(cog.on_wavelink_track_start(SimpleNamespace(player=None)))


def test_ignores_missing_or_non_messageable_home_channel(monkeypatch):
    monkeypatch.setattr(module.discord.abc, "Messageable", FakeMessageable)
    cog = OnWavelinkTracksStart(SimpleNamespace())
    player = make_player(channel=object())

    asyncio.run(cog.on_wavelink_track_start(
        SimpleNamespace(player=player, track=make_track())
    ))


def test_ignores_player_without_guild(monkeypatch):
    monkeypatch.setattr(module.discord.abc, "Messageable", FakeMessageable)
    player = make_player(FakeMessageable(), guild=None)
    player.guild = None
    cog = OnWavelinkTracksStart(SimpleNamespace())

    asyncio.run(cog.on_wavelink_track_start(
        SimpleNamespace(player=player, track=make_track())
    ))


def test_skips_announcement_for_single_track_loop(monkeypatch):
    monkeypatch.setattr(module.discord.abc, "Messageable", FakeMessageable)
    track = make_track()
    queue = SimpleNamespace(
        mode=wavelink.QueueMode.loop, loaded=track, count=1
    )
    player = make_player(FakeMessageable(), queue=queue)
    repo = AsyncMock()
    monkeypatch.setattr(module, "GuildSettingsRepository", lambda _db: repo)
    client = SimpleNamespace(db=object())

    asyncio.run(OnWavelinkTracksStart(client).on_wavelink_track_start(
        SimpleNamespace(player=player, track=track)
    ))

    repo.read.assert_not_awaited()


def test_syncs_volume_and_enabled_autoplay_and_announces_track(monkeypatch):
    monkeypatch.setattr(module.discord.abc, "Messageable", FakeMessageable)
    channel = FakeMessageable()
    channel.sent = None
    track = make_track()
    player = make_player(channel)
    repo = AsyncMock()
    repo.read.return_value = SimpleNamespace(volume=65, autoplay="enabled")
    monkeypatch.setattr(module, "GuildSettingsRepository", lambda _db: repo)
    monkeypatch.setattr(
        module.metadata, "get_original_info",
        AsyncMock(return_value={"title": "Song", "views": 42, "thumbnail": "thumb"})
    )
    monkeypatch.setattr(
        module.CustomEmbed, "create", AsyncMock(return_value="track-embed")
    )
    client = SimpleNamespace(
        db=object(),
        user=SimpleNamespace(
            name="Bot",
            display_avatar=SimpleNamespace(url="bot-avatar"),
        ),
    )

    asyncio.run(OnWavelinkTracksStart(client).on_wavelink_track_start(
        SimpleNamespace(player=player, track=track)
    ))

    repo.read.assert_awaited_once_with(123)
    player.set_volume.assert_awaited_once_with(65)
    assert player.autoplay is wavelink.AutoPlayMode.enabled
    assert channel.sent == {"embed": "track-embed"}
    assert module.CustomEmbed.create.await_args.kwargs["title"] == "Song"


def test_applies_partial_autoplay(monkeypatch):
    monkeypatch.setattr(module.discord.abc, "Messageable", FakeMessageable)
    player = make_player(FakeMessageable())
    repo = AsyncMock()
    repo.read.return_value = SimpleNamespace(volume=None, autoplay="partial")
    monkeypatch.setattr(module, "GuildSettingsRepository", lambda _db: repo)
    monkeypatch.setattr(
        module.metadata, "get_original_info",
        AsyncMock(return_value={"title": "Song"})
    )
    monkeypatch.setattr(
        module.CustomEmbed, "create", AsyncMock(return_value="embed")
    )
    client = SimpleNamespace(
        db=object(),
        user=SimpleNamespace(
            name="Bot", display_avatar=SimpleNamespace(url="avatar")
        ),
    )

    asyncio.run(OnWavelinkTracksStart(client).on_wavelink_track_start(
        SimpleNamespace(player=player, track=make_track())
    ))

    player.set_volume.assert_not_awaited()
    assert player.autoplay is wavelink.AutoPlayMode.partial


def test_defaults_to_disabled_autoplay_without_settings(monkeypatch):
    monkeypatch.setattr(module.discord.abc, "Messageable", FakeMessageable)
    player = make_player(FakeMessageable())
    repo = AsyncMock()
    repo.read.return_value = None
    monkeypatch.setattr(module, "GuildSettingsRepository", lambda _db: repo)
    monkeypatch.setattr(
        module.metadata, "get_original_info",
        AsyncMock(return_value={"title": "Song"})
    )
    monkeypatch.setattr(
        module.CustomEmbed, "create", AsyncMock(return_value="embed")
    )
    client = SimpleNamespace(
        db=object(),
        user=SimpleNamespace(
            name="Bot", display_avatar=SimpleNamespace(url="avatar")
        ),
    )

    asyncio.run(OnWavelinkTracksStart(client).on_wavelink_track_start(
        SimpleNamespace(player=player, track=make_track())
    ))

    assert player.autoplay is wavelink.AutoPlayMode.disabled


def test_continues_to_announce_when_database_sync_fails(monkeypatch):
    monkeypatch.setattr(module.discord.abc, "Messageable", FakeMessageable)
    channel = FakeMessageable()
    channel.sent = None
    player = make_player(channel)
    repo = AsyncMock()
    repo.read.side_effect = RuntimeError("database unavailable")
    monkeypatch.setattr(module, "GuildSettingsRepository", lambda _db: repo)
    monkeypatch.setattr(
        module.metadata, "get_original_info",
        AsyncMock(return_value={"title": "Song"})
    )
    monkeypatch.setattr(
        module.CustomEmbed, "create", AsyncMock(return_value="embed")
    )
    client = SimpleNamespace(
        db=object(),
        user=SimpleNamespace(
            name="Bot", display_avatar=SimpleNamespace(url="avatar")
        ),
    )

    asyncio.run(OnWavelinkTracksStart(client).on_wavelink_track_start(
        SimpleNamespace(player=player, track=make_track())
    ))

    assert channel.sent == {"embed": "embed"}
