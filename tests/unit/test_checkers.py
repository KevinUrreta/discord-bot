import asyncio
from types import SimpleNamespace

import discord
from discord.ext import commands

from src.core.exceptions import NotPlaying, SameVoiceChannelRequired, VoiceChannelRequired
from src.helpers.checkers import is_in_same_voice_channel, is_in_voice_channel, is_playing


def run_check(check, ctx):
    return asyncio.run(check.predicate(ctx))


def member(channel=None):
    return SimpleNamespace(voice=SimpleNamespace(channel=channel) if channel else None)


def test_voice_check_rejects_non_member():
    ctx = SimpleNamespace(author=SimpleNamespace(voice=None))
    try:
        run_check(is_in_voice_channel(), ctx)
        assert False, "Expected VoiceChannelRequired"
    except VoiceChannelRequired:
        pass


def test_voice_check_accepts_member_in_voice(monkeypatch):
    voice_channel = object()
    author = member(voice_channel)
    monkeypatch.setattr(discord, "Member", type(author))
    # The check's type guard is Discord's Member; use a real lightweight subclass substitute.
    ctx = SimpleNamespace(author=author)
    assert run_check(is_in_voice_channel(), ctx) is True


def test_same_voice_check_rejects_different_channels(monkeypatch):
    class FakeMember:
        def __init__(self):
            self.voice = SimpleNamespace(channel="user-channel")
    monkeypatch.setattr(discord, "Member", FakeMember)
    ctx = SimpleNamespace(author=FakeMember(), voice_client=SimpleNamespace(channel="other"))
    try:
        run_check(is_in_same_voice_channel(), ctx)
        assert False, "Expected SameVoiceChannelRequired"
    except SameVoiceChannelRequired:
        pass


def test_same_voice_check_accepts_same_channel(monkeypatch):
    class FakeMember:
        voice = SimpleNamespace(channel="same")
    monkeypatch.setattr(discord, "Member", FakeMember)
    ctx = SimpleNamespace(author=FakeMember(), voice_client=SimpleNamespace(channel="same"))
    assert run_check(is_in_same_voice_channel(), ctx) is True


def test_playing_check_rejects_idle_player():
    ctx = SimpleNamespace(voice_client=SimpleNamespace(is_playing=lambda: False))
    try:
        run_check(is_playing(), ctx)
        assert False, "Expected NotPlaying"
    except NotPlaying:
        pass


def test_playing_check_accepts_active_player():
    ctx = SimpleNamespace(voice_client=SimpleNamespace(is_playing=lambda: True))
    assert run_check(is_playing(), ctx) is True
