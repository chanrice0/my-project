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



def solve_knapsack(weights: list[int], values: list[int], capacity: int) -> int:
    """
    解决 0-1 背包问题。
    返回在容量限制下能装下的最大总价值。
    """
    model = cp_model.CpModel()
    n = len(weights)

    # 1. 定义变量 (IntVar)
    # 每个物品只有“拿(1)”或“不拿(0)”两种状态，所以用布尔变量
    # x[i] == 1 代表拿第 i 个物品，0 代表不拿
    x = [model.new_bool_var(f"item_{i}") for i in range(n)]

    # 2. 添加约束 (Add)
    # 总重量不能超过背包容量
    # sum 里面计算的是：如果拿了这件物品(1)，就算它的重量，不拿(0)就不算
    model.add(sum(weights[i] * x[i] for i in range(n)) <= capacity)

    # 3. 目标：最大化总价值 (Maximize)
    # 我们要让 sum(物品价值 * 拿不拿) 这个值尽可能大
    model.maximize(sum(values[i] * x[i] for i in range(n)))

    # 4. 求解
    solver = cp_model.CpSolver()
    status = solver.solve(model)

    # 5. 提取结果
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        # 因为我们求的是总价值，直接把目标函数的结果返回即可
        return int(solver.objective_value)
    else:
        return 0  # 找不到解



def solve_scheduling(num_employees: int, num_shifts: int) -> list[list[int]]:
    """
    解决简单的排班问题。
    返回一个二维矩阵：schedule[员工][班次]，1 代表上班，0 代表休息。
    """
    model = cp_model.CpModel()

    # 1. 定义变量 (IntVar)
    # 这是一个二维矩阵，每个元素是布尔变量（0或1）
    # shifts[i][j] 表示 第 i 个员工是否在 第 j 个班次上班
    shifts = []
    for i in range(num_employees):
        employee_shifts = []
        for j in range(num_shifts):
            employee_shifts.append(model.new_bool_var(f"emp_{i}_shift_{j}"))
        shifts.append(employee_shifts)

    # 2. 添加约束 (Add)
    # 规则一：每个班次必须正好有 1 个人上班
    # 也就是竖着看，每一列的和必须是 1
    for j in range(num_shifts):
        model.add(sum(shifts[i][j] for i in range(num_employees)) == 1)

    # 规则二：每个员工每天最多只能上 1 个班次
    # 也就是横着看，每一行的和必须小于等于 1
    for i in range(num_employees):
        model.add(sum(shifts[i][j] for j in range(num_shifts)) <= 1)

    # 3. 目标：最小化 (Minimize)
    # 如果我们没有特殊偏好，求解器随便给个解就行。
    # 但为了让求解器有方向，我们设定一个目标：最小化总排班人数（比如节约人力成本）
    # 虽然有 3 个班次，至少得有 3 个人次上班，但我们可以强制让求解器去追求这个最小值。
    total_working_shifts = sum(
        shifts[i][j] for i in range(num_employees) for j in range(num_shifts)
    )
    model.minimize(total_working_shifts)

    # 4. 求解
    solver = cp_model.CpSolver()
    status = solver.solve(model)

    # 5. 提取结果
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        result_grid: list[list[int]] = []
        for i in range(num_employees):
            row: list[int] = []
            for j in range(num_shifts):
                # 获取每个格子的值（0 或 1）
                row.append(int(solver.value(shifts[i][j])))
            result_grid.append(row)
        return result_grid
    else:
        # 如果没有解，返回全 0 矩阵
        return [[0] * num_shifts for _ in range(num_employees)]