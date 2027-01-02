# Copyright (c) Microsoft Corporation. All rights reserved.
# Licensed under the MIT License.

import importlib
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest


def test_benchmark_failure_stops_memory_monitor(monkeypatch):
    pytest.importorskip("pandas")
    pytest.importorskip("psutil")
    pytest.importorskip("tqdm")
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "benchmark" / "python"))
    benchmark = importlib.import_module("benchmark_e2e")
    monitor = Mock()
    monkeypatch.setattr(benchmark, "threading", SimpleNamespace(Thread=Mock(return_value=monitor)))
    monkeypatch.setattr(benchmark, "run_benchmark", Mock(side_effect=ValueError("invalid prompt")))
    monkeypatch.setattr(benchmark, "stop_monitoring", False)

    with pytest.raises(ValueError, match="invalid prompt"):
        benchmark.run_benchmark_memory(None, 1, 16, 1, 17)

    monitor.start.assert_called_once_with()
    assert benchmark.stop_monitoring
    monitor.join.assert_called_once_with()
