"""排班模型：D2 的 solve_scheduling 函数，搬进 SchedulingModel 类。"""

from __future__ import annotations

import time
from typing import Any

from ortools.sat.python import cp_model

from .base import BaseModel, SolveResult, map_sat_status, require_keys


class SchedulingModel(BaseModel):
    """极简排班：每个班次正好 1 人，每个员工最多上 1 个班次。

    输入：{"num_employees": 3, "num_shifts": 3}
    输出：solution 是二维列表 schedule[员工][班次]，1 上班 / 0 休息
    目标：最小化总上班人次
    """

    name = "scheduling"

    def solve(self, instance: dict[str, Any]) -> SolveResult:
        require_keys(instance, "num_employees", "num_shifts", model=self.name)

        num_employees = int(instance["num_employees"])
        num_shifts = int(instance["num_shifts"])

        if num_employees <= 0 or num_shifts <= 0:
            raise ValueError("num_employees 和 num_shifts 都必须是正整数")
        if num_employees < num_shifts:
            # 每个班次必须 1 人，员工却比班次少，必然无解。
            # 与其让求解器返回 infeasible，不如直接告诉用户哪里填错了。
            raise ValueError(
                f"员工数 {num_employees} 小于班次数 {num_shifts}："
                "每个班次都要 1 个人，这样一定排不出来"
            )

        t0 = time.perf_counter()

        model = cp_model.CpModel()

        shifts = [
            [model.new_bool_var(f"emp_{i}_shift_{j}") for j in range(num_shifts)]
            for i in range(num_employees)
        ]

        # 规则一：每个班次正好 1 人（列和 == 1）
        for j in range(num_shifts):
            model.add(sum(shifts[i][j] for i in range(num_employees)) == 1)

        # 规则二：每个员工最多 1 个班次（行和 <= 1）
        for i in range(num_employees):
            model.add(sum(shifts[i][j] for j in range(num_shifts)) <= 1)

        # 目标：让总上班人次尽量少
        model.minimize(
            sum(shifts[i][j] for i in range(num_employees) for j in range(num_shifts))
        )

        solver = cp_model.CpSolver()
        status = solver.solve(model)
        elapsed = time.perf_counter() - t0
        status_name = map_sat_status(solver, status)

        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            schedule = [
                [int(solver.value(shifts[i][j])) for j in range(num_shifts)]
                for i in range(num_employees)
            ]
            return SolveResult(
                status=status_name,
                objective=float(solver.objective_value),
                solution=schedule,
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
