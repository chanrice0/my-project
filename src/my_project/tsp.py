"""兼容层（D7 新增）：D3/D4 的函数名保持不变，内部全部转发到 co_solver_kit.models。"""

from __future__ import annotations

from co_solver_kit.models.cvrp import (
    CVRPModel,
    solve_cvrp_clustered,
    solve_cvrp_column_generation_simplified,
)
from co_solver_kit.models.tsp import TSPModel

__all__ = [
    "solve_cvrp",
    "solve_cvrp_clustered",
    "solve_cvrp_column_generation_simplified",
    "solve_tsp_dp",
    "solve_tsp_routing",
]


def solve_tsp_dp(dist_matrix: list[list[int]]) -> tuple[list[int], int, float]:
    """旧接口：返回 (路径, 最短距离, 耗时秒数)。"""
    result = TSPModel().solve({"dist_matrix": dist_matrix, "method": "dp"})
    return result.solution, int(result.objective or 0), result.solve_time


def solve_tsp_routing(dist_matrix: list[list[int]]) -> tuple[list[int], int, float]:
    """旧接口：返回 (路径, 最短距离, 耗时秒数)。"""
    result = TSPModel().solve({"dist_matrix": dist_matrix, "method": "routing"})
    return result.solution or [], int(result.objective or 0), result.solve_time


def solve_cvrp(
    dist_matrix: list[list[int]],
    demands: list[int],
    vehicle_capacity: int,
    num_vehicles: int,
) -> tuple[list[list[int]], int, float]:
    """旧接口：返回 (每辆车的路线, 总距离, 耗时秒数)。"""
    result = CVRPModel().solve(
        {
            "dist_matrix": dist_matrix,
            "demands": demands,
            "vehicle_capacity": vehicle_capacity,
            "num_vehicles": num_vehicles,
        }
    )
    return result.solution or [], int(result.objective or 0), result.solve_time
