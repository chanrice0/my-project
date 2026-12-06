"""CO Solver Kit：把数独、背包、排班、TSP、CVRP 统一成同一种调用方式。

    from co_solver_kit import get_model, solve

    result = solve("tsp", {"dist_matrix": [[0, 1], [1, 0]]})
    print(result.status, result.objective, result.solution)
"""

from __future__ import annotations

from co_solver_kit.models import (
    MODEL_REGISTRY,
    BaseModel,
    CVRPModel,
    KnapsackModel,
    SchedulingModel,
    SolveResult,
    SudokuModel,
    TSPModel,
    get_model,
    solve,
)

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
