import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import discord
from discord.ext import commands

from src.app.events.debug.on_command_error import OnCommandError
from src.helpers.embed import CustomEmbed


def make_context():
    return SimpleNamespace(
        command=SimpleNamespace(qualified_name="test"),
        author=SimpleNamespace(
            display_name="Tester",
            display_avatar=SimpleNamespace(url="https://example.test/avatar.png"),
        ),
        send=AsyncMock(),
    )


def test_command_not_found_is_ignored():
    ctx = make_context()
    asyncio.run(OnCommandError(None).on_command_error(ctx, commands.CommandNotFound("x")))
    ctx.send.assert_not_awaited()


def test_missing_argument_uses_expected_translation(monkeypatch):
    create = AsyncMock(return_value="embed")
    monkeypatch.setattr(CustomEmbed, "create", create)
    ctx = make_context()

    class MockParameter:
        name = "value"
        displayed_name = "value"

    error = commands.MissingRequiredArgument(MockParameter())

    asyncio.run(OnCommandError(None).on_command_error(ctx, error))

    assert create.await_args.kwargs["key"] == "app.errors.command.missing_argument"
    ctx.send.assert_awaited_once_with(embed="embed")


def test_bad_argument_uses_invalid_argument_translation(monkeypatch):
    create = AsyncMock(return_value="embed")
    monkeypatch.setattr(CustomEmbed, "create", create)
    ctx = make_context()

    asyncio.run(OnCommandError(None).on_command_error(ctx, commands.BadArgument("bad")))

    assert create.await_args.kwargs["key"] == "app.errors.command.invalid_argument"


def test_user_and_bot_permission_errors_are_distinguished(monkeypatch):
    create = AsyncMock(return_value="embed")
    monkeypatch.setattr(CustomEmbed, "create", create)
    handler = OnCommandError(None)

    ctx = make_context()
    asyncio.run(handler.on_command_error(ctx, commands.MissingPermissions(["manage_messages"])))
    assert create.await_args.kwargs["key"] == "app.errors.command.missing_permissions"

    create.reset_mock()
    asyncio.run(handler.on_command_error(ctx, commands.BotMissingPermissions(["manage_messages"])))
    assert create.await_args.kwargs["key"] == "app.errors.command.bot_missing_permissions"


def test_cooldown_response_includes_retry_time(monkeypatch):
    create = AsyncMock(return_value="cooldown embed")
    monkeypatch.setattr(CustomEmbed, "create", create)
    ctx = make_context()
    error = commands.CommandOnCooldown(
        commands.Cooldown(1, 10), 2.34, commands.BucketType.user
    )

    asyncio.run(OnCommandError(None).on_command_error(ctx, error))

    assert create.await_args.kwargs["key"] == "app.errors.command.cooldown"
    assert create.await_args.kwargs["seconds"] == "2.3"
    ctx.send.assert_awaited_once_with(embed="cooldown embed")


def test_unknown_error_uses_unexpected_translation(monkeypatch):
    create = AsyncMock(return_value="embed")
    monkeypatch.setattr(CustomEmbed, "create", create)
    ctx = make_context()

    asyncio.run(OnCommandError(None).on_command_error(ctx, RuntimeError("unexpected")))

    assert create.await_args.kwargs["key"] == "app.errors.command.unexpected"


def test_send_error_swallows_expected_discord_and_format_errors(monkeypatch):
    create = AsyncMock(side_effect=ValueError("bad translation"))
    monkeypatch.setattr(CustomEmbed, "create", create)
    ctx = make_context()

    asyncio.run(OnCommandError(None).on_command_error(ctx, commands.MissingPermissions(["ban_members"])))

    ctx.send.assert_not_awaited()
