"""TSP 模型：把 D3 的两种算法（状态压缩 DP / OR-Tools Routing）收进 TSPModel。"""

from __future__ import annotations

import time
from typing import Any

from ortools.constraint_solver import pywrapcp, routing_enums_pb2  # type: ignore[import-untyped]

from .base import BaseModel, SolveResult, check_dist_matrix, require_keys

# 城市数不超过它时，auto 模式用 DP（能保证最优）；超过就用 Routing
DP_CITY_LIMIT = 12
# DP 再往上就会吃掉几百 MB 内存，硬性拦一下
DP_HARD_LIMIT = 16


class TSPModel(BaseModel):
    """旅行商问题：从一个仓库出发，走遍所有城市再回来，要求总距离最短。

    输入：{"dist_matrix": [[...], ...], "method": "auto" | "dp" | "routing"}
    输出：solution 是路径（首尾都是 0），如 [0, 1, 3, 2, 0]
    目标：最小化总距离

    两种算法的区别（很重要）：
    - dp      : 精确算法，城市数 <= 16 时能用，结果一定是全局最优 -> status = "optimal"
    - routing : 启发式算法，多快都能跑，但不保证最优 -> status = "feasible"
    """

    name = "tsp"

    def solve(self, instance: dict[str, Any]) -> SolveResult:
        require_keys(instance, "dist_matrix", model=self.name)

        dist = check_dist_matrix(instance["dist_matrix"])
        n = len(dist)

        method = str(instance.get("method", "auto")).lower()
        if method == "auto":
            method = "dp" if n <= DP_CITY_LIMIT else "routing"
        if method not in ("dp", "routing"):
            raise ValueError(f"method 只能是 auto / dp / routing，收到的是 {method!r}")

        if method == "dp" and n > DP_HARD_LIMIT:
            raise ValueError(
                f"城市数 {n} 超过 DP 的上限 {DP_HARD_LIMIT}，请改用 method='routing'"
            )

        t0 = time.perf_counter()

        if method == "dp":
            path, total = tsp_dp(dist)
            return SolveResult(
                status="optimal",  # DP 是精确算法，求到的一定是最优解
                objective=float(total),
                solution=path,
                solve_time=time.perf_counter() - t0,
                model=self.name,
            )

        time_limit = instance.get("time_limit")
        route, route_total = tsp_routing(dist, time_limit_seconds=time_limit)
        elapsed = time.perf_counter() - t0

        if route is None:
            return SolveResult(
                status="infeasible",
                objective=None,
                solution=None,
                solve_time=elapsed,
                model=self.name,
            )

        return SolveResult(
            status="feasible",  # 启发式算法，只能说“找到了一条可行路线”
            objective=float(route_total),
            solution=route,
            solve_time=elapsed,
            model=self.name,
        )


def tsp_dp(dist_matrix: list[list[float]]) -> tuple[list[int], float]:
    """状态压缩 DP（Held-Karp），返回 (路径, 最短距离)。

    dp[mask][u] = 已经走过 mask 这些城市、最后停在 u 时的最短距离。
    mask 的第 i 位是 1，表示城市 i 已经走过。
    """
    n = len(dist_matrix)
    if n <= 1:
        return [0, 0], 0.0

    inf = float("inf")
    size = 1 << n
    dp = [[inf] * n for _ in range(size)]
    parent = [[-1] * n for _ in range(size)]
    dp[1][0] = 0.0  # 只走过城市 0，站在 0 号城市，距离 0

    for mask in range(size):
        for u in range(n):
            if dp[mask][u] == inf:
                continue
            base = dp[mask][u]
            for v in range(n):
                if mask & (1 << v):  # v 已经走过
                    continue
                new_mask = mask | (1 << v)
                new_dist = base + dist_matrix[u][v]
                if new_dist < dp[new_mask][v]:
                    dp[new_mask][v] = new_dist
                    parent[new_mask][v] = u

    # 最后一步：从某个城市回到 0
    full = size - 1
    best = inf
    last = -1
    for u in range(1, n):
        cand = dp[full][u] + dist_matrix[u][0]
        if cand < best:
            best, last = cand, u

    # 顺着 parent 回溯出路径
    path: list[int] = []
    mask, cur = full, last
    while cur != -1:
        path.append(cur)
        prev = parent[mask][cur]
        mask ^= 1 << cur
        cur = prev
    path.reverse()
    path.append(0)  # 补上回到起点的 0

    return path, best


def tsp_routing(
    dist_matrix: list[list[float]],
    time_limit_seconds: float | None = None,
) -> tuple[list[int] | None, float]:
    """用 OR-Tools Routing 求 TSP，返回 (路径, 总距离)；无解时路径为 None。

    time_limit_seconds 给了就开启 GUIDED_LOCAL_SEARCH 并限时，通常更接近最优；
    不给就只跑一次 PATH_CHEAPEST_ARC，速度快但质量一般。
    """
    n = len(dist_matrix)
    manager = pywrapcp.RoutingIndexManager(n, 1, 0)
    routing = pywrapcp.RoutingModel(manager)

    def distance_callback(from_index: int, to_index: int) -> int:
        a = manager.IndexToNode(from_index)
        b = manager.IndexToNode(to_index)
        return round(dist_matrix[a][b])

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    if time_limit_seconds:
        params.local_search_metaheuristic = (
            routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
        )
        params.time_limit.FromSeconds(int(time_limit_seconds))

    solution = routing.SolveWithParameters(params)
    if not solution:
        return None, 0.0

    path: list[int] = []
    total = 0.0
    index = routing.Start(0)
    while not routing.IsEnd(index):
        path.append(manager.IndexToNode(index))
        previous_index = index
        index = solution.Value(routing.NextVar(index))
        total += routing.GetArcCostForVehicle(previous_index, index, 0)

    path.append(manager.IndexToNode(index))  # 回到起点，就是 0
    return path, total
