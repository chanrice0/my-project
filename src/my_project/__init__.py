from __future__ import annotations

from ortools.sat.python import cp_model


def solve_sudoku(puzzle: list[list[int]]) -> list[list[int]] | None:
    """解决数独问题"""
    model = cp_model.CpModel()

    # 1. 定义变量 IntVar
    # 9x9 的格子，每个格子是一个 1-9 的整数变量
    # 格式：cells[row][col]
    cells = []
    for i in range(9):
        row = []
        for j in range(9):
            row.append(model.new_int_var(1, 9, f"cell_{i}_{j}"))
        cells.append(row)

    # 2. 添加约束 Add
    # 规则一：每一行不能有重复数字
    for i in range(9):
        model.add_all_different(cells[i])

    # 规则二：每一列不能有重复数字
    for j in range(9):
        model.add_all_different([cells[i][j] for i in range(9)])

    # 规则三：每一个 3x3 的宫格不能有重复数字
    for box_row in range(3):
        for box_col in range(3):
            box = []
            for i in range(3):
                for j in range(3):
                    box.append(cells[box_row * 3 + i][box_col * 3 + j])
            model.add_all_different(box)

    # 规则四：把题目里给定的已知数字固定住
    for i in range(9):
        for j in range(9):
            if puzzle[i][j] != 0:  # 0 代表空格
                model.add(cells[i][j] == puzzle[i][j])

    # 3. 求解（数独不需要 Minimize/Maximize，找到可行解即可）
    solver = cp_model.CpSolver()
    status = solver.solve(model)

    # 4. 提取结果
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        # 把求解器里的变量值拿出来，变成普通的二维列表
        final_grid: list[list[int]] = []
        for i in range(9):
            final_row: list[int] = []
            for j in range(9):
                final_row.append(solver.value(cells[i][j])) # type: ignore
            final_grid.append(final_row)
        return final_grid
    else:
        return None  # 无解
