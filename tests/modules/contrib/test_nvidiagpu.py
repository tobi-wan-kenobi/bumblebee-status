import pytest

from unittest import mock

import core.config
import modules.contrib.nvidiagpu


def test_load_module():
    __import__("modules.contrib.nvidiagpu")


def test_utilization_parses_uppercase_gpu_label():
    output = """
    Utilization
        GPU                                            : 37 %
        Memory                                         : 12 %
    """
    config = core.config.Config([
        "-p",
        "nvidiagpu.format={gpu_usage_pct}/{mem_io_pct}",
    ])
    module = modules.contrib.nvidiagpu.Module(config=config, theme=None)

    with mock.patch("modules.contrib.nvidiagpu.util.cli.execute", return_value=output):
        module.update()

    assert module.utilization(None) == "37/12"

