"""D7 验收测试：5 个模型接口统一 + CLI 能跑。

跑法：uv run pytest -q
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from co_solver_kit.models import MODEL_REGISTRY, get_model

ROOT = Path(__file__).resolve().parent
INSTANCES = ROOT / "instances"
MODEL_NAMES = ["sudoku", "knapsack", "scheduling", "tsp", "cvrp"]


def test_registry_has_exactly_five_models():
    assert sorted(MODEL_REGISTRY) == sorted(MODEL_NAMES)


@pytest.mark.parametrize("name", MODEL_NAMES)
def test_every_model_follows_the_contract(name):
    instance = json.loads((INSTANCES / f"{name}.json").read_text(encoding="utf-8"))
    result = get_model(name).solve(instance)

    # 这 7 条断言，就是 D7 说的“接口统一”
    assert result.model == name
    assert result.status in ("optimal", "feasible")
    assert isinstance(result.solve_time, float) and result.solve_time >= 0
    assert result.objective is None or isinstance(result.objective, float)
    assert result.solution is not None
    json.dumps(result.solution)  # 必须能 JSON 序列化


def test_unknown_model_has_friendly_message():
    with pytest.raises(KeyError) as excinfo:
        get_model("no_such_model")
    assert "tsp" in str(excinfo.value)


def test_missing_field_has_friendly_message():
    with pytest.raises(KeyError) as excinfo:
        get_model("knapsack").solve({"weights": [1, 2]})
    assert "capacity" in str(excinfo.value)


@pytest.mark.parametrize("name", MODEL_NAMES)
def test_cli_runs(name):
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "co_solver_kit.run",
            "--model",
            name,
            "--instance",
            f"instances/{name}.json",
        ],
        check=False,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=180,
    )
    assert proc.returncode == 0, proc.stderr
    assert name in proc.stdout
    assert "耗时" in proc.stdout
