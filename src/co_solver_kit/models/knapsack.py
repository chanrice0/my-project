"""0-1 背包模型：D1 的 solve_knapsack 函数，搬进 KnapsackModel 类。"""

from __future__ import annotations

import time
from typing import Any

from ortools.sat.python import cp_model

from .base import BaseModel, SolveResult, map_sat_status, require_keys


class KnapsackModel(BaseModel):
    """0-1 背包。

    输入：{"weights": [...], "values": [...], "capacity": 5}
    输出：solution 是被选中的物品下标列表，例如 [0, 1]
    目标：最大化总价值
    """

    name = "knapsack"

    def solve(self, instance: dict[str, Any]) -> SolveResult:
        require_keys(instance, "weights", "values", "capacity", model=self.name)

        weights = [int(w) for w in instance["weights"]]
        values = [int(v) for v in instance["values"]]
        capacity = int(instance["capacity"])
        n = len(weights)

        if len(values) != n:
            raise ValueError(f"weights 有 {n} 个，values 有 {len(values)} 个，必须一样长")
        if capacity < 0:
            raise ValueError("capacity（容量）不能是负数")
        if any(w < 0 for w in weights) or any(v < 0 for v in values):
            raise ValueError("weights 和 values 都不能有负数")

        t0 = time.perf_counter()

        # 边界情况：一件物品都没有
        if n == 0:
            return SolveResult(
                status="optimal",
                objective=0.0,
                solution=[],
                solve_time=time.perf_counter() - t0,
                model=self.name,
            )

        model = cp_model.CpModel()

        # x[i] == 1 表示第 i 件物品放进背包
        x = [model.new_bool_var(f"item_{i}") for i in range(n)]

        # 约束：总重量 <= 容量
        model.add(sum(weights[i] * x[i] for i in range(n)) <= capacity)

        # 目标：总价值最大
        model.maximize(sum(values[i] * x[i] for i in range(n)))

        solver = cp_model.CpSolver()
        status = solver.solve(model)
        elapsed = time.perf_counter() - t0
        status_name = map_sat_status(solver, status)

        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            # 多返回一个“选了哪些物品”，比只返回总价值有用得多
            chosen = [i for i in range(n) if solver.value(x[i]) == 1]
            return SolveResult(
                status=status_name,
                objective=float(solver.objective_value),
                solution=chosen,
                solve_time=elapsed,
                model=self.name,
            )

        return SolveResult(
            status=status_name,
            objective=None,
            solution=None,
            solve_time=elapsed,
            model=self.name,
        )
