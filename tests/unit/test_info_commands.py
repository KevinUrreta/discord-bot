import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

from src.app.commands.info.guild_stats import Server
from src.app.commands.info.members import Members
from src.helpers.embed import CustomEmbed


def make_context(guild):
    return SimpleNamespace(
        guild=guild,
        author=SimpleNamespace(
            display_name="Tester",
            display_avatar=SimpleNamespace(url="https://example.test/avatar.png"),
        ),
        send=AsyncMock(),
    )


def test_serverinfo_returns_without_guild():
    ctx = make_context(None)
    asyncio.run(Server(SimpleNamespace(db=None)).serverinfo.callback(Server(None), ctx))
    ctx.send.assert_not_awaited()


def test_serverinfo_reports_database_counts_and_defaults(monkeypatch):
    import src.app.commands.info.guild_stats as module

    class GuildRepo:
        def __init__(self, db): pass
        async def read(self, guild_id): return None

    class SettingsRepo:
        def __init__(self, db): pass
        async def read(self, guild_id): return None

    class MembersRepo:
        def __init__(self, db): pass
        async def list_all(self):
            return [SimpleNamespace(guild_id=7, user_id=1, joined_guild_at=None),
                    SimpleNamespace(guild_id=7, user_id=1, joined_guild_at=None),
                    SimpleNamespace(guild_id=8, user_id=2, joined_guild_at=None)]

    class UsersRepo:
        def __init__(self, db): pass
        async def read(self, user_id): return SimpleNamespace(username="oldest")

    monkeypatch.setattr(module, "GuildRepository", GuildRepo)
    monkeypatch.setattr(module, "GuildSettingsRepository", SettingsRepo)
    monkeypatch.setattr(module, "MemberRepository", MembersRepo)
    monkeypatch.setattr(module, "UserRepository", UsersRepo)
    create = AsyncMock(return_value="embed")
    monkeypatch.setattr(CustomEmbed, "create", create)
    ctx = make_context(SimpleNamespace(id=7, name="Guild"))

    command = Server(SimpleNamespace(db=None))
    asyncio.run(command.serverinfo.callback(command, ctx))

    args = create.await_args.kwargs
    assert args["member_count"] == 2
    assert args["user_count"] == 1
    assert args["prefix"] == "!"
    assert args["oldest_name"] == "oldest"
    ctx.send.assert_awaited_once_with(embed="embed")


def test_membersinfo_returns_without_guild():
    ctx = make_context(None)
    command = Members(SimpleNamespace(db=None))
    asyncio.run(command.members_info.callback(command, ctx))
    ctx.send.assert_not_awaited()


def test_membersinfo_lists_known_users_and_uses_username_fallback(monkeypatch):
    import src.app.commands.info.members as module

    class MembersRepo:
        def __init__(self, db): pass
        async def list_all(self):
            return [SimpleNamespace(guild_id=7, user_id=1),
                    SimpleNamespace(guild_id=7, user_id=2),
                    SimpleNamespace(guild_id=8, user_id=3)]

    class UsersRepo:
        def __init__(self, db): pass
        async def read(self, uid):
            return {1: SimpleNamespace(username="one"),
                    2: SimpleNamespace(username="two")}.get(uid)

    monkeypatch.setattr(module, "MemberRepository", MembersRepo)
    monkeypatch.setattr(module, "UserRepository", UsersRepo)
    create = AsyncMock(return_value="embed")
    monkeypatch.setattr(CustomEmbed, "create", create)
    guild = SimpleNamespace(id=7, get_member=lambda uid: SimpleNamespace(display_name="Nick") if uid == 1 else None)
    ctx = make_context(guild)

    command = Members(SimpleNamespace(db=None))
    asyncio.run(command.members_info.callback(command, ctx))

    names = create.await_args.kwargs["user_names"]
    assert "one (Nick)" in names
    assert "two (two)" in names
    assert create.await_args.kwargs["member_count"] == 2
