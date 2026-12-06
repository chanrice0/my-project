"""CVRP 模型：带容量约束的车辆路径问题（D4）。

除了把最基本的 CVRP 封装成 CVRPModel，还保留两个进阶算法：
- solve_cvrp_clustered                  先聚类再分区求解
- solve_cvrp_column_generation_simplified  路线池 + 集合覆盖（列生成思想）
它们暂时是普通函数，D8 可以照葫芦画瓢把它们也做成 Model 类。
"""

from __future__ import annotations

import math
import random
import time
from typing import Any

from ortools.constraint_solver import pywrapcp, routing_enums_pb2  # type: ignore[import-untyped]
from ortools.sat.python import cp_model
from sklearn.cluster import KMeans  # type: ignore[import-untyped]

from .base import BaseModel, SolveResult, check_dist_matrix, require_keys


class CVRPModel(BaseModel):
    """带容量约束的多车路径问题。

    输入：{
        "dist_matrix": [[...], ...],
        "demands": [0, 3, 4, 5],
        "vehicle_capacity": 7,
        "num_vehicles": 2,
        "time_limit": 2            # 可选，单位秒
    }
    输出：solution 是每辆车的路线，如 [[0, 1, 2, 0], [0, 3, 0]]
    目标：最小化所有车辆的总行驶距离

    和 TSP 的区别：这里有多辆车，且每辆车的总需求不能超过 vehicle_capacity。
    """

    name = "cvrp"

    def solve(self, instance: dict[str, Any]) -> SolveResult:
        require_keys(
            instance,
            "dist_matrix",
            "demands",
            "vehicle_capacity",
            "num_vehicles",
            model=self.name,
        )

        dist = check_dist_matrix(instance["dist_matrix"])
        demands = [int(d) for d in instance["demands"]]
        capacity = int(instance["vehicle_capacity"])
        num_vehicles = int(instance["num_vehicles"])
        time_limit = int(instance.get("time_limit", 2))

        n = len(dist)
        if len(demands) != n:
            raise ValueError(f"demands 有 {len(demands)} 个，但距离矩阵是 {n}x{n}，对不上")
        if capacity <= 0:
            raise ValueError("vehicle_capacity 必须是正整数")
        if num_vehicles <= 0:
            raise ValueError("num_vehicles 必须是正整数")
        if any(d < 0 for d in demands):
            raise ValueError("demands 不能有负数")
        if time_limit <= 0:
            raise ValueError("time_limit 必须是正整数（秒）")

        t0 = time.perf_counter()

        # 先做一次“总量体检”：所有客户的需求加起来，车再多也拉不完就直接判无解
        if sum(demands) > capacity * num_vehicles:
            return SolveResult(
                status="infeasible",
                objective=None,
                solution=None,
                solve_time=time.perf_counter() - t0,
                model=self.name,
            )

        routes, total = cvrp_routing(dist, demands, capacity, num_vehicles, time_limit)
        elapsed = time.perf_counter() - t0

        if not routes:
            return SolveResult(
                status="infeasible",
                objective=None,
                solution=None,
                solve_time=elapsed,
                model=self.name,
            )

        return SolveResult(
            status="feasible",  # routing 是启发式，不保证全局最优
            objective=float(total),
            solution=routes,
            solve_time=elapsed,
            model=self.name,
        )


def cvrp_routing(
    dist_matrix: list[list[float]],
    demands: list[int],
    vehicle_capacity: int,
    num_vehicles: int,
    time_limit: int = 2,
) -> tuple[list[list[int]], float]:
    """OR-Tools Routing 求解 CVRP，返回 (每条实际使用的路线, 总距离)。

    没有派出去的车（路线只有 0 -> 0）不会放进结果里。
    """
    n = len(dist_matrix)

    # 1. 管理器：n 个点、num_vehicles 辆车、起点都是 0
    manager = pywrapcp.RoutingIndexManager(n, num_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)

    # 2. 距离回调：告诉求解器“从 a 到 b 要花多少”
    def distance_callback(from_index: int, to_index: int) -> int:
        a = manager.IndexToNode(from_index)
        b = manager.IndexToNode(to_index)
        return round(dist_matrix[a][b])

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # 3. 需求回调 + 容量维度：核心约束就在这里
    def demand_callback(from_index: int) -> int:
        return demands[manager.IndexToNode(from_index)]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # 不允许多装（slack = 0）
        [vehicle_capacity] * num_vehicles,
        True,  # 从 0 开始累计载重
        "Capacity",
    )

    # 4. 搜索参数：先贪心出一条路，再用引导式局部搜索慢慢改
    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    params.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    params.time_limit.FromSeconds(time_limit)

    solution = routing.SolveWithParameters(params)
    if not solution:
        return [], 0

    # 5. 把每辆车的路线抠出来；顺手用距离矩阵自己算总距离，方便核对
    routes: list[list[int]] = []
    total = 0.0
    for vehicle_id in range(num_vehicles):
        index = routing.Start(vehicle_id)
        route: list[int] = []
        while not routing.IsEnd(index):
            route.append(manager.IndexToNode(index))
            index = solution.Value(routing.NextVar(index))
        route.append(manager.IndexToNode(index))  # 回到仓库 0

        if len(route) > 2:  # 0 -> 0 说明这辆车没派活
            routes.append(route)
            total += sum(
                dist_matrix[route[k]][route[k + 1]] for k in range(len(route) - 1)
            )

    return routes, total


def solve_cvrp_clustered(
    dist_matrix: list[list[float]],
    coords: list[tuple[int, int]],
    demands: list[int],
    vehicle_capacity: int,
    num_clusters: int,
) -> tuple[list[list[int]], float, float]:
    """先 KMeans 聚类，再在每一块里单独跑 CVRP（D4 的思路）。

    返回 (每条路线, 总距离, 耗时)。注意：这个函数刻意保留了 D4 的三元组返回，
    因为它还不是一个 Model 类。D8 可以把它改成 CVRPClusteredModel。
    """
    start_time = time.perf_counter()

    customer_coords = coords[1:]  # 第 0 个点是仓库，不参与聚类
    kmeans = KMeans(n_clusters=num_clusters, random_state=42, n_init="auto")
    labels = kmeans.fit_predict(customer_coords)

    clusters: dict[int, list[int]] = {i: [] for i in range(num_clusters)}
    for idx, label in enumerate(labels):
        clusters[int(label)].append(idx + 1)  # +1 是因为跳过了仓库

    final_routes: list[list[int]] = []
    total_dist = 0.0

    for nodes in clusters.values():
        if not nodes:
            continue

        local_nodes = [0] + nodes
        local_matrix = [[dist_matrix[i][j] for j in local_nodes] for i in local_nodes]
        local_demands = [demands[i] for i in local_nodes]

        total_cluster_demand = sum(local_demands)
        v_count = max(1, math.ceil(total_cluster_demand / vehicle_capacity))

        sub_routes, sub_dist = cvrp_routing(
            local_matrix, local_demands, vehicle_capacity, v_count
        )
        for route in sub_routes:
            final_routes.append([local_nodes[node] for node in route])
        total_dist += sub_dist

    return final_routes, total_dist, time.perf_counter() - start_time


def solve_cvrp_column_generation_simplified(
    dist_matrix: list[list[float]],
    demands: list[int],
    vehicle_capacity: int,
    num_vehicles: int,
    pool_size: int = 500,
) -> tuple[list[list[int]], float, float]:
    """简化版列生成（D4 的进阶版）。

    1. 用“地理感知”的随机启发式生成一大堆合法路线（候选列）；
    2. 用 CP-SAT 做集合覆盖：选出最少的路线覆盖所有客户，且总距离最短。

    返回 (选中的路线, 总距离, 耗时)。
    """
    start_time = time.perf_counter()
    n = len(dist_matrix)

    # ---------- 1. 生成候选路线池 ----------
    route_pool: list[list[int]] = []
    for _ in range(pool_size):
        unvisited = list(range(1, n))
        route = [0]
        current_load = 0
        current_node = 0

        while unvisited:
            # 先按距离排序，再从最近的 k 个里随机挑一个，兼顾质量和多样性
            unvisited.sort(key=lambda c: dist_matrix[current_node][c])
            k = min(5, len(unvisited))
            chosen = random.choice(unvisited[:k])

            if current_load + demands[chosen] <= vehicle_capacity:
                route.append(chosen)
                current_load += demands[chosen]
                unvisited.remove(chosen)
                current_node = chosen
            else:
                route.append(0)
                if len(route) > 2:
                    route_pool.append(route)
                route = [0]
                current_load = 0
                current_node = 0

        if len(route) > 2:
            route.append(0)
            route_pool.append(route)

    # ---------- 2. 去重（用 set 把 O(n^2) 降到 O(n)） ----------
    seen: set[tuple[int, ...]] = set()
    unique_pool: list[list[int]] = []
    for route in route_pool:
        key = tuple(route)
        if key not in seen:
            seen.add(key)
            unique_pool.append(route)

    # ---------- 3. 集合覆盖 ----------
    model = cp_model.CpModel()
    route_vars = [model.new_bool_var(f"route_{i}") for i in range(len(unique_pool))]

    # 每个客户至少被覆盖 1 次
    for cust in range(1, n):
        covering = [
            route_vars[i] for i, route in enumerate(unique_pool) if cust in route
        ]
        if not covering:
            return [], 0, time.perf_counter() - start_time
        model.add(sum(covering) >= 1)

    # 用的车不能超过 num_vehicles
    model.add(sum(route_vars) <= num_vehicles)

    route_costs = [
        sum(dist_matrix[route[i]][route[i + 1]] for i in range(len(route) - 1))
        for route in unique_pool
    ]
    model.minimize(
        sum(route_vars[i] * route_costs[i] for i in range(len(unique_pool)))
    )

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10.0
    status = solver.solve(model)

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        selected = [
            unique_pool[i] for i in range(len(unique_pool)) if solver.value(route_vars[i]) == 1
        ]
        total = sum(route_costs[i] for i in range(len(unique_pool)) if solver.value(route_vars[i]) == 1)
        return selected, total, time.perf_counter() - start_time

    return [], 0, time.perf_counter() - start_time
