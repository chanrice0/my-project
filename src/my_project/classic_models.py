import time

from ortools.graph.python import min_cost_flow  # type: ignore
from ortools.linear_solver import pywraplp  # type: ignore


def solve_min_cost_flow(
    start_nodes: list[int], 
    end_nodes: list[int], 
    capacities: list[int], 
    unit_costs: list[int], 
    supplies: list[int]
) -> tuple[list[list[int]], int, float]:
    """
    解决最小费用流问题。
    supplies: 正数代表供给节点（发货），负数代表需求节点（收货），0 代表中转。
    返回: (每条边的流量, 最小总费用, 耗时)
    """
    start_time = time.perf_counter()
    smcf = min_cost_flow.SimpleMinCostFlow()

    # 1. 添加边：起点、终点、容量、单位成本
    for i in range(len(start_nodes)):
        smcf.add_arc_with_capacity_and_unit_cost(
            start_nodes[i], end_nodes[i], capacities[i], unit_costs[i]
        )

    # 2. 设置节点的供给量
    for node, supply in enumerate(supplies):
        smcf.set_node_supply(node, supply)

    # 3. 求解
    status = smcf.solve()
    end_time = time.perf_counter()

    if status == smcf.OPTIMAL:
        # 提取每条边实际流过的货量
        flows = []
        for i in range(len(start_nodes)):
            flows.append([start_nodes[i], end_nodes[i], smcf.flow(i)])
        return flows, smcf.optimal_cost(), end_time - start_time
    else:
        return [], 0, end_time - start_time


def solve_facility_location(
    num_customers: int,
    num_facilities: int,
    fixed_costs: list[int],
    transport_costs: list[list[int]],
    customer_demands: list[int]
) -> tuple[list[bool], int, float]:
    """
    解决带容量的设施选址问题 (CFLP)。
    返回: (哪些设施被开启, 最小总成本, 耗时)
    """
    start_time = time.perf_counter()
    
    # 1. 创建 MIP 求解器 (SCIP 或 CBC)
    solver = pywraplp.Solver.CreateSolver('SCIP')
    if not solver:
        return [], 0, 0.0

    # 2. 定义变量
    # y[j]: 是否在 j 地建仓库 (0或1)
    y = [solver.BoolVar(f"open_{j}") for j in range(num_facilities)]
    
    # x[i][j]: 客户 i 的需求是否由仓库 j 满足
    x = [[solver.BoolVar(f"serve_{i}_{j}") for j in range(num_facilities)] for i in range(num_customers)]

    # 3. 约束
    # 约束一：每个客户只能由 1 个仓库服务
    for i in range(num_customers):
        solver.Add(sum(x[i][j] for j in range(num_facilities)) == 1)

    # 约束二：如果仓库没建，就不能提供服务 (x <= y)
    for i in range(num_customers):
        for j in range(num_facilities):
            solver.Add(x[i][j] <= y[j])

    # 约束三：仓库的容量限制 (假设每个仓库容量是 100)
    # 如果客户 i 由 j 服务，那 j 就要承担 i 的需求
    for j in range(num_facilities):
        solver.Add(sum(x[i][j] * customer_demands[i] for i in range(num_customers)) <= 100)

    # 4. 目标：最小化 (开仓库的固定成本 + 运输成本)
    objective = solver.Objective()
    for j in range(num_facilities):
        objective.SetCoefficient(y[j], fixed_costs[j])
    
    for i in range(num_customers):
        for j in range(num_facilities):
            objective.SetCoefficient(x[i][j], transport_costs[i][j])
    
    objective.SetMinimization()

    # 5. 求解
    status = solver.Solve()
    end_time = time.perf_counter()

    if status == pywraplp.Solver.OPTIMAL or status == pywraplp.Solver.FEASIBLE:
        opened = [bool(y[j].solution_value()) for j in range(num_facilities)]
        return opened, int(objective.Value()), end_time - start_time
    else:
        return [], 0, end_time - start_time