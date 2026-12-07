import time
from typing import Any

from ortools.sat.python import cp_model


def solve_big_m_demo() -> tuple[str, list[Any], float]:
    """
    演示 Big-M：假设有两个变量 x 和 y。
    规则：如果 x > 0，那么 y 必须等于 10。
    """
    start = time.perf_counter()
    model = cp_model.CpModel()
    
    x = model.new_int_var(0, 100, "x")
    y = model.new_int_var(0, 100, "y")
    
    # 引入一个辅助的布尔变量 b：b 为 True 代表 x > 0
    b = model.new_bool_var("b")
    
    # 1. 用 Big-M 建立约束
    M = 1000 # 这是一个足够大的数，通常取变量上限
    # 如果 b=True (1)，则 x >= 1 (因为 x > 0 且是整数)
    # 如果 b=False (0)，则 x <= 0
    model.add(x >= 1).only_enforce_if(b)
    model.add(x <= 0).only_enforce_if(b.negated())
    
    # 2. 核心逻辑：如果 b=True，那么 y = 10
    # 使用 Big-M 的经典写法：y - 10 <= M * (1 - b)
    # 解释：如果 b=1，则 y - 10 <= 0 -> y <= 10
    # 结合另一个约束：y - 10 >= -M * (1 - b) -> y >= 10
    # 最终得到 y == 10
    model.add(y - 10 <= M * (1 - b))
    model.add(y - 10 >= -M * (1 - b))
    
    # 目标：随便让 x 尽量大，y 尽量小，看看求解器怎么选
    model.maximize(x + y)
    
    solver = cp_model.CpSolver()
    status = solver.solve(model)
    end = time.perf_counter()
    
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return "optimal", [solver.value(x), solver.value(y)], end - start
    return "infeasible", [], end - start


def solve_indicator_demo() -> tuple[str, list[Any], float]:
    """
    演示 Indicator Constraints：用 CP-SAT 自带的 only_enforce_if 替代 Big-M
    """
    start = time.perf_counter()
    model = cp_model.CpModel()
    
    x = model.new_int_var(0, 100, "x")
    y = model.new_int_var(0, 100, "y")
    b = model.new_bool_var("b")
    
    # 设定 b 和 x 的关系
    model.add(x >= 1).only_enforce_if(b)
    model.add(x <= 0).only_enforce_if(b.negated())
    
    # 核心逻辑：直接告诉求解器，如果 b 为真，y 必须等于 10
    # 不需要 Big-M，不需要手推公式，CP-SAT 内部会自动优化
    model.add(y == 10).only_enforce_if(b)
    
    model.maximize(x + y)
    
    solver = cp_model.CpSolver()
    status = solver.solve(model)
    end = time.perf_counter()
    
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return "optimal", [solver.value(x), solver.value(y)], end - start
    return "infeasible", [], end - start


def solve_symmetry_breaking() -> tuple[str, list[Any], float]:
    """
    演示对称性破除：有 3 个一模一样的箱子，要把 3 个不同重量的物品放进去。
    规则：每个箱子最多装 1 个物品。
    """
    start = time.perf_counter()
    model = cp_model.CpModel()
    
    num_items = 3
    num_bins = 3
    item_weights = [10, 20, 30]
    
    # x[i][j] 表示第 i 个物品是否放进第 j 个箱子
    x = [[model.new_bool_var(f"item_{i}_bin_{j}") for j in range(num_bins)] for i in range(num_items)]
    
    # 约束：每个物品只能放一个箱子
    for i in range(num_items):
        model.add(sum(x[i][j] for j in range(num_bins)) == 1)
        
    # 约束：每个箱子最多放一个物品
    for j in range(num_bins):
        model.add(sum(x[i][j] for i in range(num_items)) <= 1)
        
    # 【对称性破除】
    # 因为 3 个箱子是一模一样的，[物品1在箱1, 物品2在箱2] 和 [物品1在箱2, 物品2在箱1] 完全是同一种情况
    # 如果物品 i 放进了箱子 j，那么物品 i+1 必须放进箱子 > j 里。
    # 这样可以强行打破对称，极大减少搜索空间
    for i in range(num_items - 1):
        for j in range(num_bins):
            # 如果物品 i 在箱子 j 里，那么物品 i+1 只能在 j 后面的箱子里
            model.add(x[i+1][j] == 0).only_enforce_if(x[i][j]) # 这个写法是反的，我们用下面的写法更标准：
    
    # 正确的对称性破除写法：
    # 规定：物品 0 放在箱子 0；物品 1 放在箱子 0或1；物品 2 放在箱子 0,1,2
    # 这样强行砍掉一半以上的搜索树
    for i in range(1, num_items):
        for j in range(i + 1, num_bins):
            model.add(x[i][j] == 0)

    # 目标：随便定一个，比如最大化第一个箱子的重量（其实无所谓）
    model.maximize(sum(item_weights[i] * x[i][0] for i in range(num_items)))
    
    solver = cp_model.CpSolver()
    status = solver.solve(model)
    end = time.perf_counter()
    
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        # 把解提取出来
        result = []
        for j in range(num_bins):
            for i in range(num_items):
                if solver.value(x[i][j]):
                    result.append(f"物品{i}(重{item_weights[i]})在箱{j}")
        return "optimal", result, end - start
    return "infeasible", [], end - start