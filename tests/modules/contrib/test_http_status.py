import pytest

pytest.importorskip("requests")

pytest.importorskip("psutil")

def test_load_module():
    __import__("modules.contrib.http_status")


import core.config
import modules.contrib.http_status


def test_failed_request_is_not_printed(mocker, capsys):
    mocker.patch(
        "modules.contrib.http_status.head", side_effect=ConnectionError("refused")
    )
    module = modules.contrib.http_status.Module(core.config.Config([]), None)
    module.update()

    assert module.widget().full_text() == "UNK != 200"
    assert module.state(module.widget()) == "warning"
    # stdout belongs to the status line
    assert capsys.readouterr().out == ""
