"""兼容层（D7 新增）。

D1~D6 里我们写的是 solve_sudoku / solve_knapsack / solve_scheduling 这些函数，
现在真正的实现已经搬进 co_solver_kit.models，这里只留一层“三行转发”。

好处：
- 旧测试、旧脚本一行都不用改；
- 逻辑只有一份，不会出现“改了新代码忘了旧函数”的 bug。
"""

from __future__ import annotations

from co_solver_kit.models.knapsack import KnapsackModel
from co_solver_kit.models.scheduling import SchedulingModel
from co_solver_kit.models.sudoku import SudokuModel


def solve_sudoku(puzzle: list[list[int]]) -> list[list[int]] | None:
    """旧接口：解不出来返回 None。"""
    result = SudokuModel().solve({"puzzle": puzzle})
    return result.solution


def solve_knapsack(weights: list[int], values: list[int], capacity: int) -> int:
    """旧接口：只返回最大总价值（int）。"""
    result = KnapsackModel().solve(
        {"weights": weights, "values": values, "capacity": capacity}
    )
    return int(result.objective or 0)


def solve_scheduling(num_employees: int, num_shifts: int) -> list[list[int]]:
    """旧接口：排不出来时返回全 0 矩阵（保持 D2 的行为）。"""
    result = SchedulingModel().solve(
        {"num_employees": num_employees, "num_shifts": num_shifts}
    )
    if result.solution is None:
        return [[0] * num_shifts for _ in range(num_employees)]
    return result.solution
