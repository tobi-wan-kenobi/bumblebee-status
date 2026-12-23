import pytest

pytest.importorskip("tkinter")

import core.config
import core.event
import core.input
import modules.contrib.arandr


@pytest.fixture(autouse=True)
def clear_events():
    core.event.clear()
    yield
    core.event.clear()


def test_load_module():
    __import__("modules.contrib.arandr")


@pytest.mark.parametrize("button", [core.input.LEFT_MOUSE, core.input.RIGHT_MOUSE])
def test_popup(mocker, button):
    popup = mocker.patch("modules.contrib.arandr.popup.menu", autospec=True)
    mocker.patch(
        "modules.contrib.arandr.execute",
        return_value="eDP-1 connected primary 1920x1080+0+0\nHDMI-1 disconnected",
    )
    mocker.patch(
        "modules.contrib.arandr.Module._get_layouts",
        return_value={"laptop.sh": ["eDP-1"], "docked.sh": ["HDMI-1"]},
    )

    config = core.config.Config([])
    module = modules.contrib.arandr.Module(config=config, theme=None)
    core.input.trigger({"button": button, "instance": module.id, "x": 0, "y": 0})

    popup.assert_called_once_with(config)
    items = [c[0][0] for c in popup.return_value.add_menuitem.call_args_list]
    assert items == ["arandr", "laptop", "eDP-1: On"]
    popup.return_value.show.assert_called_once()
