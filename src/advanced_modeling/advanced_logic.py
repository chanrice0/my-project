import time
from typing import Any

from ortools.sat.python import cp_model


def solve_piecewise_linear() -> tuple[str, Any, float]:
    """
    演示 1：分段线性化 (Piecewise Linearization)
    场景：一件商品，买 10 个以内，每个 10 元；超过 10 个的部分，每个 8 元。
    求买 x 个商品的最小成本。
    """
    start = time.perf_counter()
    model = cp_model.CpModel()

    x = model.new_int_var(0, 20, "x")
    
    # 我们引入一个布尔变量，代表是不是进入了第二段（超过10）
    is_second_tier = model.new_bool_var("is_second_tier")
    
    # 限制 is_second_tier 和 x 的关系
    # 如果 x >= 11，则 is_second_tier = True
    model.add(x >= 11).only_enforce_if(is_second_tier)
    model.add(x <= 10).only_enforce_if(is_second_tier.negated())

    # 计算成本：
    # 假设 x = 15，第一段成本 10*10 = 100，第二段成本 5*8 = 40，总成本 140。
    # 公式：cost = 10 * x - 2 * max(0, x - 10)
    # 这里的 2 就是折扣额（10 - 8）
    
    # 用一个辅助变量表示第二段的数量
    x_second = model.new_int_var(0, 10, "x_second")
    model.add(x_second == x - 10).only_enforce_if(is_second_tier)
    model.add(x_second == 0).only_enforce_if(is_second_tier.negated())

    # 目标：最小化成本
    cost = 10 * x - 2 * x_second
    model.minimize(cost)

    # 我们故意买 15 个，看看成本对不对
    model.add(x == 15)

    solver = cp_model.CpSolver()
    status = solver.solve(model)
    end = time.perf_counter()

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return "optimal", {"x": solver.value(x), "cost": solver.value(cost)}, end - start
    return "infeasible", {}, end - start


def solve_logical_constraints() -> tuple[str, Any, float]:
    """
    演示 2：逻辑约束 (Logical Constraints)
    场景：有 3 个任务 A, B, C。B 必须在 A 之后（B > A）。C 和 A 不能同时发生（互斥）。
    """
    start = time.perf_counter()
    model = cp_model.CpModel()

    # 任务的开始时间，范围 0-20
    A = model.new_int_var(0, 20, "A")
    B = model.new_int_var(0, 20, "B")
    C = model.new_int_var(0, 20, "C")

    # 1. B 必须在 A 之后 (优先级约束)
    model.add(B >= A + 2)

    # 2. A 和 C 不能同时发生，且 A 先发生则 C 必须 A+5 之后发生。
    # 这里我们简单点：A 和 C 互斥（比如需要用同一台机器）
    # 引入布尔变量 b_ac：True 代表 A 在 C 前面，False 代表 C 在 A 前面
    b_ac = model.new_bool_var("b_ac")
    model.add(A + 3 <= C).only_enforce_if(b_ac)
    model.add(C + 4 <= A).only_enforce_if(b_ac.negated())

    # 目标：让三个任务尽早完成（最小化最后一个任务的时间）
    makespan = model.new_int_var(0, 30, "makespan")
    model.add(makespan >= A)
    model.add(makespan >= B)
    model.add(makespan >= C)
    model.minimize(makespan)

    solver = cp_model.CpSolver()
    status = solver.solve(model)
    end = time.perf_counter()

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return "optimal", {
            "A": solver.value(A), 
            "B": solver.value(B), 
            "C": solver.value(C), 
            "makespan": solver.value(makespan)
        }, end - start
    return "infeasible", {}, end - start


def solve_relaxation_bounds() -> tuple[str, Any, float]:
    """
    演示 3：松弛与下界 (Relaxation & Bounds)
    场景：一个背包容量 10。物品重量和价值已知。我们想在代码层面看看“下界”怎么用。
    """
    start = time.perf_counter()
    model = cp_model.CpModel()

    # 假设我们有一个背包问题，我们需要最大化价值
    # 但是，如果我们提前知道一个“下界”（比如必须大于等于 50），我们可以把这个约束加进去
    
    x = [model.new_bool_var(f"x_{i}") for i in range(3)]
    weights = [4, 5, 6]
    values = [20, 30, 40]
    capacity = 10

    # 重量约束
    model.add(sum(weights[i] * x[i] for i in range(3)) <= capacity)
    
    # 目标：最大化价值
    obj = sum(values[i] * x[i] for i in range(3))
    model.maximize(obj)

    # 【松弛与下界技巧】
    # 假设我们通过别的算法（比如贪心算法）算出来，价值绝对不可能低于 50。
    # 加上这个约束，求解器就可以直接砍掉所有价值小于 50 的分支，搜得更快。
    model.add(obj >= 50)

    solver = cp_model.CpSolver()
    status = solver.solve(model)
    end = time.perf_counter()

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return "optimal", {"value": solver.value(obj)}, end - start
    return "infeasible", {}, end - start