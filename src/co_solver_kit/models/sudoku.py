"""数独模型：D1 的 solve_sudoku 函数，搬进 SudokuModel 类。"""

from __future__ import annotations

import time
from typing import Any

from ortools.sat.python import cp_model

from .base import BaseModel, SolveResult, map_sat_status, require_keys


class SudokuModel(BaseModel):
    """9x9 标准数独。

    输入：{"puzzle": [[...9 个数...], ...9 行...]}，0 表示空格
    输出：solution 是填满的 9x9 列表；无解时 solution 为 None
    目标：没有目标函数（只要可行解），所以 objective 恒为 None
    """

    name = "sudoku"

    def solve(self, instance: dict[str, Any]) -> SolveResult:
        require_keys(instance, "puzzle", model=self.name)
        puzzle = _check_puzzle(instance["puzzle"])

        t0 = time.perf_counter()

        model = cp_model.CpModel()

        # 1. 81 个变量，每个取值 1~9
        cells = [
            [model.new_int_var(1, 9, f"cell_{r}_{c}") for c in range(9)]
            for r in range(9)
        ]

        # 2. 三条基本规则：行、列、宫都不能重复
        for r in range(9):
            model.add_all_different(cells[r])

        for c in range(9):
            model.add_all_different([cells[r][c] for r in range(9)])

        for box_r in range(3):
            for box_c in range(3):
                box = [
                    cells[box_r * 3 + i][box_c * 3 + j]
                    for i in range(3)
                    for j in range(3)
                ]
                model.add_all_different(box)

        # 3. 题面给定的数字钉死
        for r in range(9):
            for c in range(9):
                if puzzle[r][c] != 0:
                    model.add(cells[r][c] == puzzle[r][c])

        solver = cp_model.CpSolver()
        status = solver.solve(model)
        elapsed = time.perf_counter() - t0
        status_name = map_sat_status(solver, status)

        if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
            grid = [[solver.value(cells[r][c]) for c in range(9)] for r in range(9)]
            return SolveResult(
                status=status_name,
                objective=None,
                solution=grid,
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


def _check_puzzle(puzzle: Any) -> list[list[int]]:
    """把输入规整成 9x9 的 int 列表，顺便检查格式。"""
    if not isinstance(puzzle, (list, tuple)) or len(puzzle) != 9:
        raise ValueError("puzzle 必须是 9 行的二维列表")

    grid: list[list[int]] = []
    for r, row in enumerate(puzzle):
        if not isinstance(row, (list, tuple)) or len(row) != 9:
            raise ValueError(f"puzzle 第 {r} 行必须是 9 个数字")
        grid.append([int(v) for v in row])

    for r in range(9):
        for c in range(9):
            if not 0 <= grid[r][c] <= 9:
                raise ValueError(f"puzzle[{r}][{c}] = {grid[r][c]} 不合法，只能是 0~9")

    return grid
