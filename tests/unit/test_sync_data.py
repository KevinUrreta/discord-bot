import asyncio
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

from src.app.tasks import sync_data as module
from src.app.tasks.sync_data import SyncData


async def async_members(items):
    for item in items:
        yield item


def make_cog(client):
    # Evita iniciar el loop periódico durante las pruebas.
    cog = object.__new__(SyncData)
    cog.client = client
    return cog


def patch_repositories(monkeypatch, guilds, settings, users, members):
    monkeypatch.setattr(module, "GuildRepository", lambda _db: guilds)
    monkeypatch.setattr(module, "GuildSettingsRepository", lambda _db: settings)
    monkeypatch.setattr(module, "UserRepository", lambda _db: users)
    monkeypatch.setattr(module, "MemberRepository", lambda _db: members)


def make_repositories():
    guilds = SimpleNamespace(
        read=AsyncMock(), create=AsyncMock(), update=AsyncMock(),
        list_all=AsyncMock(return_value=[]), delete=AsyncMock()
    )
    settings = SimpleNamespace(
        read=AsyncMock(), create=AsyncMock()
    )
    users = SimpleNamespace(
        read=AsyncMock(), create=AsyncMock(), update=AsyncMock()
    )
    members = SimpleNamespace(
        read=AsyncMock(), create=AsyncMock(), update=AsyncMock(),
        list_all=AsyncMock(return_value=[]), delete=AsyncMock()
    )
    return guilds, settings, users, members


def test_creates_missing_guild_settings_user_and_membership(monkeypatch):
    guilds, settings, users, members = make_repositories()
    guild_joined = datetime(2026, 1, 1, tzinfo=timezone.utc)
    user_created = datetime(2020, 1, 1, tzinfo=timezone.utc)
    joined_guild = datetime(2025, 1, 1, tzinfo=timezone.utc)
    member = SimpleNamespace(
        id=20, name="new-user", created_at=user_created,
        nick="nickname", joined_at=joined_guild
    )
    guild = SimpleNamespace(
        id=10, name="new-guild",
        me=SimpleNamespace(joined_at=guild_joined),
        fetch_members=lambda limit=None: async_members([member])
    )
    guilds.read.return_value = None
    settings.read.return_value = None
    users.read.return_value = None
    members.read.return_value = None
    patch_repositories(monkeypatch, guilds, settings, users, members)
    cog = make_cog(SimpleNamespace(db=object(), guilds=[guild]))

    asyncio.run(cog.sync_db_loop.coro(cog))

    guilds.create.assert_awaited_once_with(
        id=10, name="new-guild", joined_at=guild_joined
    )
    settings.create.assert_awaited_once_with(guild_id=10)
    users.create.assert_awaited_once_with(
        id=20, username="new-user", created_at=user_created
    )
    members.create.assert_awaited_once_with(
        guild_id=10, user_id=20,
        nickname="nickname", joined_guild_at=joined_guild
    )


def test_updates_changed_guild_user_and_membership_and_removes_stale_records(monkeypatch):
    guilds, settings, users, members = make_repositories()
    joined = datetime(2025, 1, 1, tzinfo=timezone.utc)
    member = SimpleNamespace(
        id=20, name="renamed-user", created_at=joined,
        nick="new-nick", joined_at=joined
    )
    guild = SimpleNamespace(
        id=10, name="renamed-guild",
        me=SimpleNamespace(joined_at=joined),
        fetch_members=lambda limit=None: async_members([member])
    )
    guilds.read.return_value = SimpleNamespace(name="old-guild", joined_at=None)
    guilds.list_all.return_value = [
        SimpleNamespace(id=10), SimpleNamespace(id=99)
    ]
    settings.read.return_value = SimpleNamespace()
    users.read.return_value = SimpleNamespace(username="old-user")
    members.read.return_value = SimpleNamespace(
        nickname="old-nick", joined_guild_at=None
    )
    members.list_all.return_value = [
        SimpleNamespace(guild_id=10, user_id=21),
        SimpleNamespace(guild_id=99, user_id=98),
    ]
    patch_repositories(monkeypatch, guilds, settings, users, members)
    cog = make_cog(SimpleNamespace(db=object(), guilds=[guild]))

    asyncio.run(cog.sync_db_loop.coro(cog))

    guilds.update.assert_awaited_once_with(
        10, name="renamed-guild", joined_at=joined
    )
    users.update.assert_awaited_once_with(20, username="renamed-user")
    members.update.assert_awaited_once_with(
        10, 20, nickname="new-nick", joined_guild_at=joined
    )
    members.delete.assert_awaited_once_with(10, 21)
    guilds.delete.assert_awaited_once_with(99)


def test_does_not_update_unchanged_records(monkeypatch):
    guilds, settings, users, members = make_repositories()
    joined = datetime(2025, 1, 1, tzinfo=timezone.utc)
    member = SimpleNamespace(
        id=20, name="same-user", created_at=joined,
        nick="same-nick", joined_at=joined
    )
    guild = SimpleNamespace(
        id=10, name="same-guild",
        me=SimpleNamespace(joined_at=joined),
        fetch_members=lambda limit=None: async_members([member])
    )
    guilds.read.return_value = SimpleNamespace(name="same-guild", joined_at=joined)
    settings.read.return_value = SimpleNamespace()
    users.read.return_value = SimpleNamespace(username="same-user")
    members.read.return_value = SimpleNamespace(
        nickname="same-nick", joined_guild_at=joined
    )
    patch_repositories(monkeypatch, guilds, settings, users, members)
    cog = make_cog(SimpleNamespace(db=object(), guilds=[guild]))

    asyncio.run(cog.sync_db_loop.coro(cog))

    guilds.create.assert_not_awaited()
    guilds.update.assert_not_awaited()
    settings.create.assert_not_awaited()
    users.create.assert_not_awaited()
    users.update.assert_not_awaited()
    members.create.assert_not_awaited()
    members.update.assert_not_awaited()
    members.delete.assert_not_awaited()
    guilds.delete.assert_not_awaited()


def test_member_without_joined_at_does_not_include_joined_date(monkeypatch):
    guilds, settings, users, members = make_repositories()
    member = SimpleNamespace(
        id=20, name="user", created_at=None, nick=None, joined_at=None
    )
    guild = SimpleNamespace(
        id=10, name="guild", me=None,
        fetch_members=lambda limit=None: async_members([member])
    )
    guilds.read.return_value = None
    settings.read.return_value = SimpleNamespace()
    users.read.return_value = None
    members.read.return_value = None
    patch_repositories(monkeypatch, guilds, settings, users, members)
    cog = make_cog(SimpleNamespace(db=object(), guilds=[guild]))

    asyncio.run(cog.sync_db_loop.coro(cog))

    members.create.assert_awaited_once_with(
        guild_id=10, user_id=20, nickname=None
    )


def test_logs_repository_error_without_propagating(monkeypatch):
    guilds, settings, users, members = make_repositories()
    guilds.read.side_effect = RuntimeError("database unavailable")
    patch_repositories(monkeypatch, guilds, settings, users, members)
    guild = SimpleNamespace(id=10, name="guild", me=None)
    cog = make_cog(SimpleNamespace(db=object(), guilds=[guild]))

    asyncio.run(cog.sync_db_loop.coro(cog))

    guilds.read.assert_awaited_once_with(10)
    settings.read.assert_not_awaited()
