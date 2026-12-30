import pytest

pytest.importorskip("xkbgroup")

import core.config
import modules.core.layout_xkb

def test_load_module():
    __import__("modules.core.layout-xkb")

def test_load_symbolic_link_module():
    __import__("modules.core.layout_xkb")


def build_module(mocker, **keyboard):
    mocker.patch("modules.core.layout_xkb.XKeyboard", **keyboard)
    config = core.config.Config(["-p", "layout_xkb.highlight_if_not=de"])
    return modules.core.layout_xkb.Module(config, None)


def test_highlighted_layout_is_not_printed(mocker, capsys):
    keyboard = mocker.Mock(group_symbol="us", group_variant=None)
    module = build_module(mocker, return_value=keyboard)

    assert module.widget().full_text() == "us"
    assert module.state(module.widget()) == ["warning"]
    # stdout belongs to the status line
    assert capsys.readouterr().out == ""


def test_error_is_not_printed(mocker, capsys):
    module = build_module(mocker, side_effect=Exception("no display"))

    assert module.widget().full_text() == "n/a"
    assert capsys.readouterr().out == ""
