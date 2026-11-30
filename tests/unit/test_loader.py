from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from discord.ext import commands

from src.core import loader as module


def prepare_tree(tmp_path, monkeypatch, files):
    """Create the loader's expected src/app tree and redirect its __file__."""
    src = tmp_path / "src"
    (src / "core").mkdir(parents=True)
    fake_file = src / "core" / "loader.py"
    fake_file.write_text("# test loader path", encoding="utf-8")
    monkeypatch.setattr(module, "__file__", str(fake_file))

    created = {}
    for cog_type, category, filename in files:
        path = src / "app" / cog_type / category / filename
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# synthetic module", encoding="utf-8")
        created[(cog_type, category, filename)] = path
    return created


def make_cog(module_name, class_name="ExampleCog"):
    def init(self, client):
        self.client = client
    return type(
        class_name,
        (commands.Cog,),
        {"__module__": module_name, "__init__": init},
    )


@pytest.mark.asyncio
async def test_loads_cog_and_logs_success(monkeypatch, tmp_path):
    prepare_tree(tmp_path, monkeypatch, [("commands", "music", "play.py")])
    module_name = "src.app.commands.music.play"
    cog_class = make_cog(module_name)
    fake_module = SimpleNamespace(__name__=module_name, ExampleCog=cog_class)
    importer = Mock(return_value=fake_module)
    monkeypatch.setattr(module.importlib, "import_module", importer)
    client = SimpleNamespace(add_cog=AsyncMock())
    info = Mock()
    monkeypatch.setattr(module.logger, "info", info)

    await module.load_module(client)

    importer.assert_called_once_with(module_name)
    client.add_cog.assert_awaited_once()
    assert isinstance(client.add_cog.await_args.args[0], cog_class)
    assert client.add_cog.await_args.args[0].client is client
    assert any("Commands | music | successfully loaded (1)" in str(c.args[0]) for c in info.call_args_list)


@pytest.mark.asyncio
async def test_loads_multiple_cogs_defined_in_same_module(monkeypatch, tmp_path):
    prepare_tree(tmp_path, monkeypatch, [("events", "messages", "handlers.py")])
    module_name = "src.app.events.messages.handlers"
    first = make_cog(module_name, "FirstCog")
    second = make_cog(module_name, "SecondCog")
    fake_module = SimpleNamespace(__name__=module_name, FirstCog=first, SecondCog=second)
    monkeypatch.setattr(module.importlib, "import_module", Mock(return_value=fake_module))
    client = SimpleNamespace(add_cog=AsyncMock())
    info = Mock()
    monkeypatch.setattr(module.logger, "info", info)

    await module.load_module(client)

    assert client.add_cog.await_count == 2
    assert any("Events | messages | successfully loaded (2)" in str(c.args[0]) for c in info.call_args_list)


@pytest.mark.asyncio
async def test_ignores_private_files(monkeypatch, tmp_path):
    prepare_tree(tmp_path, monkeypatch, [("commands", "music", "_private.py")])
    importer = Mock()
    monkeypatch.setattr(module.importlib, "import_module", importer)
    client = SimpleNamespace(add_cog=AsyncMock())

    await module.load_module(client)

    importer.assert_not_called()
    client.add_cog.assert_not_awaited()


@pytest.mark.asyncio
async def test_ignores_missing_module_directories(monkeypatch, tmp_path):
    # The src tree exists, but app/commands, app/events and app/tasks do not.
    src = tmp_path / "src"
    (src / "core").mkdir(parents=True)
    fake_file = src / "core" / "loader.py"
    fake_file.write_text("# test", encoding="utf-8")
    monkeypatch.setattr(module, "__file__", str(fake_file))
    importer = Mock()
    monkeypatch.setattr(module.importlib, "import_module", importer)
    client = SimpleNamespace(add_cog=AsyncMock())
    info, error = Mock(), Mock()
    monkeypatch.setattr(module.logger, "info", info)
    monkeypatch.setattr(module.logger, "error", error)

    await module.load_module(client)

    importer.assert_not_called()
    info.assert_not_called()
    error.assert_not_called()


@pytest.mark.asyncio
async def test_module_without_cog_is_imported_but_not_registered(monkeypatch, tmp_path):
    prepare_tree(tmp_path, monkeypatch, [("commands", "info", "helpers.py")])
    module_name = "src.app.commands.info.helpers"
    fake_module = SimpleNamespace(__name__=module_name, helper_function=lambda: None)
    importer = Mock(return_value=fake_module)
    monkeypatch.setattr(module.importlib, "import_module", importer)
    client = SimpleNamespace(add_cog=AsyncMock())
    info = Mock()
    monkeypatch.setattr(module.logger, "info", info)

    await module.load_module(client)

    importer.assert_called_once_with(module_name)
    client.add_cog.assert_not_awaited()
    info.assert_not_called()


@pytest.mark.asyncio
async def test_ignores_cog_class_imported_from_another_module(monkeypatch, tmp_path):
    prepare_tree(tmp_path, monkeypatch, [("tasks", "sync", "task.py")])
    module_name = "src.app.tasks.sync.task"
    imported_cog = make_cog("some.other.module")
    fake_module = SimpleNamespace(__name__=module_name, ImportedCog=imported_cog)
    monkeypatch.setattr(module.importlib, "import_module", Mock(return_value=fake_module))
    client = SimpleNamespace(add_cog=AsyncMock())

    await module.load_module(client)

    client.add_cog.assert_not_awaited()


@pytest.mark.asyncio
async def test_import_error_is_logged_and_loader_continues(monkeypatch, tmp_path):
    prepare_tree(
        tmp_path,
        monkeypatch,
        [("commands", "music", "broken.py"), ("commands", "music", "working.py")],
    )
    broken_name = "src.app.commands.music.broken"
    working_name = "src.app.commands.music.working"
    working_cog = make_cog(working_name)
    working_module = SimpleNamespace(__name__=working_name, WorkingCog=working_cog)

    def import_side_effect(name):
        if name == broken_name:
            raise ImportError("dependencia no disponible")
        return working_module

    monkeypatch.setattr(module.importlib, "import_module", Mock(side_effect=import_side_effect))
    client = SimpleNamespace(add_cog=AsyncMock())
    error = Mock()
    info = Mock()
    monkeypatch.setattr(module.logger, "error", error)
    monkeypatch.setattr(module.logger, "info", info)

    await module.load_module(client)

    client.add_cog.assert_awaited_once()
    assert any("Error loading broken.py | ImportError" in str(c.args[0]) for c in error.call_args_list)


@pytest.mark.asyncio
async def test_add_cog_error_is_logged(monkeypatch, tmp_path):
    prepare_tree(tmp_path, monkeypatch, [("commands", "music", "play.py")])
    module_name = "src.app.commands.music.play"
    cog_class = make_cog(module_name)
    fake_module = SimpleNamespace(__name__=module_name, ExampleCog=cog_class)
    monkeypatch.setattr(module.importlib, "import_module", Mock(return_value=fake_module))
    client = SimpleNamespace(add_cog=AsyncMock(side_effect=RuntimeError("registro fallido")))
    error = Mock()
    monkeypatch.setattr(module.logger, "error", error)

    await module.load_module(client)

    client.add_cog.assert_awaited_once()
    assert any("Error loading play.py | RuntimeError: registro fallido" in str(c.args[0]) for c in error.call_args_list)


@pytest.mark.asyncio
async def test_cog_instantiation_error_is_logged(monkeypatch, tmp_path):
    prepare_tree(tmp_path, monkeypatch, [("events", "guilds", "broken_cog.py")])
    module_name = "src.app.events.guilds.broken_cog"

    class BrokenCog(commands.Cog):
        def __init__(self, client):
            raise ValueError("constructor fallido")

    BrokenCog.__module__ = module_name
    fake_module = SimpleNamespace(__name__=module_name, BrokenCog=BrokenCog)
    monkeypatch.setattr(module.importlib, "import_module", Mock(return_value=fake_module))
    client = SimpleNamespace(add_cog=AsyncMock())
    error = Mock()
    monkeypatch.setattr(module.logger, "error", error)

    await module.load_module(client)

    client.add_cog.assert_not_awaited()
    assert any("Error loading broken_cog.py | ValueError: constructor fallido" in str(c.args[0]) for c in error.call_args_list)
