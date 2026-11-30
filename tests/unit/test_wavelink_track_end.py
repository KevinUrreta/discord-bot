import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import discord
import wavelink

from src.app.events.wavelink import on_wavelink_track_end as module
from src.app.events.wavelink.on_wavelink_track_end import OnWavelinkTrackEnd


def make_player(*, queue=None, channel=True, autoplay=None, playing=False,
                current=None, stop_requested=False, home=None):
    if queue is None:
        queue = SimpleNamespace(
            mode=wavelink.QueueMode.normal,
            loaded=None,
            is_empty=True,
            get=Mock(return_value="next-track"),
        )
    return SimpleNamespace(
        channel=object() if channel else None,
        guild=SimpleNamespace(id=123),
        autoplay=autoplay or wavelink.AutoPlayMode.disabled,
        queue=queue,
        playing=playing,
        current=current,
        stop_requested=stop_requested,
        home=home,
        play=AsyncMock(),
        disconnect=AsyncMock(),
    )


def test_ignores_missing_player_or_voice_channel():
    cog = OnWavelinkTrackEnd(None)

    asyncio.run(cog.on_wavelink_track_end(SimpleNamespace(player=None)))

    player = make_player(channel=False)
    asyncio.run(cog.on_wavelink_track_end(SimpleNamespace(player=player)))
    player.play.assert_not_awaited()
    player.disconnect.assert_not_awaited()


def test_autoplay_leaves_next_track_to_lavalink():
    player = make_player(autoplay=wavelink.AutoPlayMode.enabled)
    cog = OnWavelinkTrackEnd(None)

    asyncio.run(cog.on_wavelink_track_end(SimpleNamespace(player=player)))

    player.play.assert_not_awaited()
    player.disconnect.assert_not_awaited()


def test_loop_replays_loaded_track_when_player_is_not_playing():
    queue = SimpleNamespace(
        mode=wavelink.QueueMode.loop,
        loaded="loaded-track",
        is_empty=False,
        get=Mock(return_value="loop-track"),
    )
    player = make_player(queue=queue)
    cog = OnWavelinkTrackEnd(None)

    asyncio.run(cog.on_wavelink_track_end(SimpleNamespace(player=player)))

    player.play.assert_awaited_once_with("loop-track")
    player.disconnect.assert_not_awaited()


def test_empty_loop_queue_returns_to_normal_mode(monkeypatch):
    monkeypatch.setattr(module.asyncio, "sleep", AsyncMock())
    queue = SimpleNamespace(
        mode=wavelink.QueueMode.loop,
        loaded=None,
        is_empty=True,
        get=Mock(),
    )
    player = make_player(queue=queue)
    cog = OnWavelinkTrackEnd(None)

    asyncio.run(cog.on_wavelink_track_end(SimpleNamespace(player=player)))

    assert queue.mode == wavelink.QueueMode.normal
    player.disconnect.assert_awaited_once_with()


def test_plays_next_queued_track():
    queue = SimpleNamespace(
        mode=wavelink.QueueMode.normal,
        loaded=None,
        is_empty=False,
        get=Mock(return_value="next-track"),
    )
    player = make_player(queue=queue)
    cog = OnWavelinkTrackEnd(None)

    asyncio.run(cog.on_wavelink_track_end(SimpleNamespace(player=player)))

    queue.get.assert_called_once_with()
    player.play.assert_awaited_once_with("next-track")
    player.disconnect.assert_not_awaited()


def test_does_not_disconnect_if_playback_resumes_during_idle_wait(monkeypatch):
    queue = SimpleNamespace(
        mode=wavelink.QueueMode.normal,
        loaded=None,
        is_empty=True,
        get=Mock(),
    )
    player = make_player(queue=queue)

    async def resume_during_wait(_delay):
        player.playing = True

    monkeypatch.setattr(module.asyncio, "sleep", resume_during_wait)
    cog = OnWavelinkTrackEnd(None)

    asyncio.run(cog.on_wavelink_track_end(SimpleNamespace(player=player)))

    player.disconnect.assert_not_awaited()


def test_disconnects_after_idle_delay_and_notifies_messageable_channel(monkeypatch):
    class FakeMessageable(discord.abc.Messageable):
        async def _get_channel(self):
            return self

        async def send(self, **kwargs):
            self.sent = kwargs

    channel = FakeMessageable()
    channel.sent = None
    monkeypatch.setattr(module.discord.abc, "Messageable", FakeMessageable)
    monkeypatch.setattr(module.asyncio, "sleep", AsyncMock())
    monkeypatch.setattr(
        module.CustomEmbed, "create", AsyncMock(return_value="idle-embed")
    )
    player = make_player(home=channel)
    cog = OnWavelinkTrackEnd(SimpleNamespace())

    asyncio.run(cog.on_wavelink_track_end(SimpleNamespace(player=player)))

    player.disconnect.assert_awaited_once_with()
    assert channel.sent == {"embed": "idle-embed"}
    module.CustomEmbed.create.assert_awaited_once()


def test_stop_requested_resets_flag_and_does_not_play_queue(monkeypatch):
    monkeypatch.setattr(module.asyncio, "sleep", AsyncMock())
    queue = SimpleNamespace(
        mode=wavelink.QueueMode.normal,
        loaded=None,
        is_empty=False,
        get=Mock(return_value="queued-track"),
    )
    player = make_player(queue=queue, stop_requested=True)
    cog = OnWavelinkTrackEnd(None)

    asyncio.run(cog.on_wavelink_track_end(SimpleNamespace(player=player)))

    assert player.stop_requested is False
    player.play.assert_not_awaited()
