import time

from ortools.constraint_solver import pywrapcp, routing_enums_pb2 # type: ignore


# ----------------- 版本一：动态规划 (DP) -----------------
def solve_tsp_dp(dist_matrix: list[list[int]]) -> tuple[list[int], int, float]:
    """
    使用状态压缩 DP 解决 TSP。
    返回: (最佳路径, 最短距离, 耗时秒数)
    注意：只适合城市数量 <= 12 的情况。
    """
    start_time = time.perf_counter()
    n = len(dist_matrix)
    
    # dp[mask][i] 表示访问了 mask 集合的城市，且最后停在城市 i 的最短距离
    # 初始化为无穷大
    INF = float('inf')
    dp = [[INF] * n for _ in range(1 << n)]
    dp[1][0] = 0  # 从城市 0 出发
    
    # parent 用于记录路径，方便最后回溯
    parent = [[-1] * n for _ in range(1 << n)]

    for mask in range(1 << n):
        for u in range(n):
            if dp[mask][u] == INF:
                continue
            # 尝试去下一个没去过的城市 v
            for v in range(n):
                if not (mask & (1 << v)):  # 如果 v 不在 mask 里
                    new_mask = mask | (1 << v)
                    new_dist = dp[mask][u] + dist_matrix[u][v]
                    if new_dist < dp[new_mask][v]:
                        dp[new_mask][v] = new_dist
                        parent[new_mask][v] = u

    # 找回到起点的最短总距离
    final_mask = (1 << n) - 1
    min_dist = INF
    last_city = -1
    for i in range(1, n):
        dist = dp[final_mask][i] + dist_matrix[i][0]
        if dist < min_dist:
            min_dist = dist
            last_city = i

    # 回溯路径
    path = []
    curr_mask = final_mask
    curr_city = last_city
    while curr_city != -1:
        path.append(curr_city)
        prev_city = parent[curr_mask][curr_city]
        curr_mask = curr_mask ^ (1 << curr_city)
        curr_city = prev_city
        
    path.reverse() # 现在它看起来像 [0, x, y, z, last_city]
    path.append(0) # 【关键修改】在最后再补一个 0，让它变成 [0, x, y, z, last_city, 0]

    end_time = time.perf_counter()
    return path, int(min_dist), end_time - start_time


# ----------------- 版本二：OR-Tools Routing -----------------
def solve_tsp_routing(dist_matrix: list[list[int]]) -> tuple[list[int], int, float]:
    """
    使用 OR-Tools Routing 解决 TSP。
    返回: (最佳路径, 最短距离, 耗时秒数)
    """
    start_time = time.perf_counter()
    n = len(dist_matrix)

    # 1. 创建路由索引管理器和路由模型（1 辆车，起点是 0）
    manager = pywrapcp.RoutingIndexManager(n, 1, 0)
    routing = pywrapcp.RoutingModel(manager)

    # 2. 注册距离回调函数
    def distance_callback(from_index: int, to_index: int) -> int:
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return dist_matrix[from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)

    # 3. 设置每条边的成本
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # 4. 设置搜索策略（启发式搜索）
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )

    # 5. 求解
    solution = routing.SolveWithParameters(search_parameters)

    # 6. 提取结果
    if solution:
        path = []
        index = routing.Start(0)
        route_distance = 0
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            path.append(node)
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_distance += routing.GetArcCostForVehicle(previous_index, index, 0)
        
        path.append(0)  # 回到起点
        end_time = time.perf_counter()
        return path, int(route_distance), end_time - start_time
    else:
        end_time = time.perf_counter()
        return [], 0, end_time - start_time