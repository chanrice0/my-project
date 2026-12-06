"""模型包：注册表 + 工厂函数。

以后想加新模型（比如最小费用流），只要：
1. 新建 models/min_cost_flow.py，写一个 MinCostFlowModel(BaseModel)；
2. 在这个文件里 import 它，并在 MODEL_REGISTRY 里登记一行。
CLI 会自动多出一个 --model 选项，其它代码一行都不用改。
"""

from __future__ import annotations

from typing import Any

from .base import BaseModel, SolveResult
from .cvrp import CVRPModel
from .knapsack import KnapsackModel
from .scheduling import SchedulingModel
from .sudoku import SudokuModel
from .tsp import TSPModel

# 名字 -> 类。注意 key 直接取类的 name 属性，避免两处写重了不一致。
MODEL_REGISTRY: dict[str, type[BaseModel]] = {
    SudokuModel.name: SudokuModel,
    KnapsackModel.name: KnapsackModel,
    SchedulingModel.name: SchedulingModel,
    TSPModel.name: TSPModel,
    CVRPModel.name: CVRPModel,
}


def get_model(name: str) -> BaseModel:
    """根据名字拿到一个模型实例。"""
    try:
        model_class = MODEL_REGISTRY[name]
    except KeyError:
        available = ", ".join(sorted(MODEL_REGISTRY))
        raise KeyError(f"未知模型 {name!r}，可选的有：{available}") from None
    return model_class()


def solve(name: str, instance: dict[str, Any]) -> SolveResult:
    """一行搞定：solve("tsp", {"dist_matrix": ...})。"""
    return get_model(name).solve(instance)


__all__ = [
    "MODEL_REGISTRY",
    "BaseModel",
    "CVRPModel",
    "KnapsackModel",
    "SchedulingModel",
    "SolveResult",
    "SudokuModel",
    "TSPModel",
    "get_model",
    "solve",
]
