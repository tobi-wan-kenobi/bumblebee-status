import pytest

pytest.importorskip("tkinter")

import core.config
import core.event
import core.input
import modules.core.vault


@pytest.fixture(autouse=True)
def clear_events():
    core.event.clear()
    yield
    core.event.clear()


def test_load_module():
    __import__("modules.core.vault")


def test_popup_with_nested_directories(mocker, tmp_path):
    (tmp_path / "email.gpg").touch()
    (tmp_path / ".git").mkdir()
    (tmp_path / "web" / "work").mkdir(parents=True)
    (tmp_path / "web" / "work" / "wiki.gpg").touch()

    menus = [mocker.MagicMock(name=name) for name in ("root", "web", "work")]
    popup = mocker.patch("util.popup.menu", autospec=True, side_effect=menus)
    root, web, work = menus

    config = core.config.Config(["-p", "vault.location={}".format(tmp_path)])
    module = modules.core.vault.Module(config=config, theme=None)
    core.input.trigger(
        {"button": core.input.LEFT_MOUSE, "instance": module.id, "x": 0, "y": 0}
    )

    assert popup.call_args_list == [
        mocker.call(config, leave=False),
        mocker.call(config, root, leave=False),
        mocker.call(config, web, leave=False),
    ]
    root.add_menuitem.assert_called_once_with("email", callback=mocker.ANY)
    root.add_cascade.assert_called_once_with("web", web)
    web.add_cascade.assert_called_once_with("work", work)
    work.add_menuitem.assert_called_once_with("wiki", callback=mocker.ANY)
    root.show.assert_called_once()
