import time
import random
import math
from ortools.sat.python import cp_model

def solve_tsp_with_tuning(num_cities: int, max_time: float, mip_gap: float, threads: int) -> dict:
    """
    演示如何使用 CP-SAT 的 time_limit, mip_gap, threads。
    这里的模型用最基础的整数规划来解 TSP (基于坐标的最短哈密顿回路)。
    为了演示效果，我们用 MTZ 约束（虽然 CP-SAT 有专门的 Routing，但这里为了调参演示）。
    """
    # 1. 生成随机坐标和距离矩阵
    random.seed(42)
    coords = [(random.randint(0, 100), random.randint(0, 100)) for _ in range(num_cities)]
    dist = [[0]*num_cities for _ in range(num_cities)]
    for i in range(num_cities):
        for j in range(num_cities):
            if i != j:
                dist[i][j] = round(math.dist(coords[i], coords[j]))

    # 2. 建立模型
    model = cp_model.CpModel()
    x = [[model.new_bool_var(f"x_{i}_{j}") for j in range(num_cities)] for i in range(num_cities)]
    u = [model.new_int_var(0, num_cities-1, f"u_{i}") for i in range(num_cities)] # 辅助变量(MTZ)

    # 每个城市出度 1
    for i in range(num_cities):
        model.add(sum(x[i][j] for j in range(num_cities) if i != j) == 1)
    # 每个城市入度 1
    for j in range(num_cities):
        model.add(sum(x[i][j] for i in range(num_cities) if i != j) == 1)
    # MTZ 消除子回路
    for i in range(1, num_cities):
        for j in range(1, num_cities):
            if i != j:
                model.add(u[i] - u[j] + num_cities * x[i][j] <= num_cities - 1)

    # 目标：最小化总距离
    model.minimize(sum(x[i][j] * dist[i][j] for i in range(num_cities) for j in range(num_cities) if i != j))

    # 3. 设置求解器参数 (三大神器)
    solver = cp_model.CpSolver()
    
    # [神器一] Time Limit：最多跑几秒
    solver.parameters.max_time_in_seconds = max_time
    
    # [神器二] MIP Gap：差距小于这个值就提前交卷（0.01 代表 1%）
    solver.parameters.relative_gap_limit = mip_gap
    
    # [神器三] Threads：使用几个 CPU 核心。设为 0 代表由求解器自动决定（通常是用满）
    solver.parameters.num_search_workers = threads
    
    # 记录开始时间
    start = time.perf_counter()
    status = solver.solve(model)
    end = time.perf_counter()

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        # 获取当前解的状态
        return {
            "status": "OPTIMAL" if status == cp_model.OPTIMAL else "FEASIBLE",
            "objective": solver.objective_value,
            "best_bound": solver.best_objective_bound, # 理论下界
            "time": end - start,
            "gap": (solver.objective_value - solver.best_objective_bound) / solver.objective_value * 100
        }
    return {"status": "INFEASIBLE", "time": end - start}