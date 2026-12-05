import math
import random
import time

from ortools.constraint_solver import pywrapcp, routing_enums_pb2  # type: ignore
from ortools.sat.python import cp_model
from sklearn.cluster import KMeans  # type: ignore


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



def solve_cvrp(
    dist_matrix: list[list[int]], 
    demands: list[int], 
    vehicle_capacity: int, 
    num_vehicles: int
) -> tuple[list[list[int]], int, float]:
    """
    解决 CVRP 问题。
    返回: (每辆车的路线, 总距离, 耗时)
    """
    start_time = time.perf_counter()
    n = len(dist_matrix)

    # 1. 创建管理器和模型（注意这里不再只有 1 辆车了）
    manager = pywrapcp.RoutingIndexManager(n, num_vehicles, 0)
    routing = pywrapcp.RoutingModel(manager)

    # 2. 注册距离回调
    def distance_callback(from_index: int, to_index: int) -> int:
        from_node = manager.IndexToNode(from_index)
        to_node = manager.IndexToNode(to_index)
        return dist_matrix[from_node][to_node]

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    # ------------------ 核心：容量约束 ------------------
    # 注册需求回调函数，用来告诉求解器每个点需要卸多少货
    def demand_callback(from_index: int) -> int:
        from_node = manager.IndexToNode(from_index)
        return demands[from_node]

    demand_callback_index = routing.RegisterUnaryTransitCallback(demand_callback)

    # 给求解器加上“容量维度”
    # 意思就是：每辆车走的路线上，累加的需求量不能超过 vehicle_capacity
    routing.AddDimensionWithVehicleCapacity(
        demand_callback_index,
        0,  # null capacity slack（不需要额外弹性）
        [vehicle_capacity] * num_vehicles,  # 每辆车的最大容量
        True,  # 车辆从 0 开始计算剩余容量
        "Capacity",
    )
    # ----------------------------------------------------

    # 3. 设置搜索策略
    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )
    # 为了尽量少用车，可以加一个引导策略
    search_parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    search_parameters.time_limit.FromSeconds(2) # 给它 2 秒的求解时间

    # 4. 求解
    solution = routing.SolveWithParameters(search_parameters)
    end_time = time.perf_counter()

    if not solution:
        return [], 0, end_time - start_time

    # 5. 提取每辆车的路线
    routes = []
    total_distance = 0
    for vehicle_id in range(num_vehicles):
        index = routing.Start(vehicle_id)
        route = []
        route_distance = 0
        
        while not routing.IsEnd(index):
            node = manager.IndexToNode(index)
            route.append(node)
            previous_index = index
            index = solution.Value(routing.NextVar(index))
            route_distance += routing.GetArcCostForVehicle(previous_index, index, vehicle_id)
            
        # 把最后回到起点的 0 也加上
        route.append(manager.IndexToNode(index))
        routes.append(route)
        total_distance += route_distance

    return routes, int(total_distance), end_time - start_time



def solve_cvrp_clustered(
    dist_matrix: list[list[int]], 
    coords: list[tuple[int, int]], 
    demands: list[int], 
    vehicle_capacity: int, 
    num_clusters: int
) -> tuple[list[list[int]], int, float]:
    """
    先聚类，再分别求解各个区域的 CVRP。
    假设每个聚类区域分配 1 辆车（这里简化处理）。
    """
    start_time = time.perf_counter()
    
    # 1. 把坐标给 KMeans 进行聚类
    # 注意：我们给的是客户点，不包括仓库点(0)
    customer_coords = coords[1:]
    kmeans = KMeans(n_clusters=num_clusters, random_state=42, n_init="auto")
    labels = kmeans.fit_predict(customer_coords)
    
    # 2. 按聚类结果把客户分到不同区域
    clusters: dict[int, list[int]] = {i: [] for i in range(num_clusters)}
    for idx, label in enumerate(labels):
        actual_node_id = idx + 1 # 加 1 是因为跳过了仓库 0
        clusters[label].append(actual_node_id)
        
    final_routes = []
    total_dist = 0
    
    # 3. 对每个区域单独用 OR-Tools 求解
    for nodes in clusters.values():
        if not nodes:
            continue
            
        # 每个区域的节点 = 仓库(0) + 该区域的客户
        local_nodes = [0] + nodes
        
        # 提取局部距离矩阵
        local_matrix = [[dist_matrix[i][j] for j in local_nodes] for i in local_nodes]
        local_demands = [demands[i] for i in local_nodes]
        
        # 估算这个区域需要几辆车
        total_cluster_demand = sum(local_demands)
        v_count = max(1, math.ceil(total_cluster_demand / vehicle_capacity))
        
        # 调用我们之前写好的 solve_cvrp
        # 注意：为了演示，这里每辆车跑一个集群，限制时间 2 秒
        sub_routes, sub_dist, _ = solve_cvrp(
            local_matrix, local_demands, vehicle_capacity, v_count
        )
        
        # 把局部的节点 ID 映射回全局 ID
        for route in sub_routes:
            if len(route) > 2:
                global_route = [local_nodes[node_idx] for node_idx in route]
                final_routes.append(global_route)
        total_dist += sub_dist
        
    end_time = time.perf_counter()
    return final_routes, total_dist, end_time - start_time


def solve_cvrp_column_generation_simplified(
    dist_matrix: list[list[int]], 
    demands: list[int], 
    vehicle_capacity: int, 
    num_vehicles: int,
    pool_size: int = 500
) -> tuple[list[list[int]], int, float]:
    """
    简化版列生成：
    1. 随机生成大量满足容量约束的局部路线（生成候选列）。
    2. 用 CP-SAT 做集合覆盖：选出最少的路线，覆盖所有客户，总距离最短。
    """
    start_time = time.perf_counter()
    n = len(dist_matrix)
    list(range(1, n))
    
    # # 1.1 生成路线池（启发式生成候选列）这个方法随机生成的路线不好：在剩下的所有客户里闭着眼睛摸一个。
    # route_pool = []
    # for _ in range(pool_size):
    #     # 随机打乱客户，贪心塞入，直到容量满
    #     random.shuffle(customers)
    #     route = [0]
    #     current_load = 0
    #     for cust in customers:
    #         if current_load + demands[cust] <= vehicle_capacity:
    #             route.append(cust)
    #             current_load += demands[cust]
    #     route.append(0)
    #     if len(route) > 2:
    #         route_pool.append(route)
        
    # 1.2 生成路线池（带地理感知的启发式生成候选列）：睁着眼睛看，从离我最近的 5 个客户里挑一个顺路的。
    route_pool = []
    
    # 为了让每次生成的路线稍微不同，我们多循环几次
    for _ in range(pool_size):
        unvisited = list(range(1, n))
        route = [0]
        current_load = 0
        current_node = 0
        
        while unvisited:
            # 【核心优化】：找出离当前点最近的几个未访问客户
            # 按距离对 unvisited 进行排序
            unvisited.sort(key=lambda c: dist_matrix[current_node][c])
            
            # 从最近的 5 个客户里随机挑一个（保留一定的随机性，防止每次都生成一模一样的路线）
            # 如果剩下的客户不到 5 个，就全挑
            k = min(5, len(unvisited))
            chosen_cust = random.choice(unvisited[:k])
            
            # 检查容量装不装得下
            if current_load + demands[chosen_cust] <= vehicle_capacity:
                route.append(chosen_cust)
                current_load += demands[chosen_cust]
                unvisited.remove(chosen_cust)
                current_node = chosen_cust
            else:
                # 装不下了，这辆车回仓库
                route.append(0)
                # 记录这条路线（必须至少访问了1个客户）
                if len(route) > 2:
                    route_pool.append(route)
                
                # 派下一辆车
                route = [0]
                current_load = 0
                current_node = 0
       
        # 循环结束时，把最后一辆车也记下来
        if len(route) > 2:
            route.append(0)
            route_pool.append(route)   
     
    # 去重（防止完全一样的路线）
    unique_pool = []
    for r in route_pool:
        if r not in unique_pool:
            unique_pool.append(r)
            
    # 2. 用 CP-SAT 做集合覆盖
    model = cp_model.CpModel()
    # 每个路线有一个布尔变量：选还是不选
    route_vars = [model.new_bool_var(f"route_{i}") for i in range(len(unique_pool))]
    
    # 约束：每个客户必须被覆盖至少 1 次
    for cust in range(1, n):
        covering_routes = [route_vars[i] for i, r in enumerate(unique_pool) if cust in r]
        if not covering_routes:
            # 如果找不到覆盖该客户的路线，直接返回空
            return [], 0, time.perf_counter() - start_time
        model.add(sum(covering_routes) >= 1)
        
    # 约束：选出的路线总数不能超过车辆数
    model.add(sum(route_vars) <= num_vehicles)
    
    # 目标：最小化总距离
    route_costs = []
    for r in unique_pool:
        cost = sum(dist_matrix[r[i]][r[i+1]] for i in range(len(r)-1))
        route_costs.append(cost)
    model.minimize(sum(route_vars[i] * route_costs[i] for i in range(len(unique_pool))))
    
    # 3. 求解
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = 10.0
    status = solver.solve(model)
    
    end_time = time.perf_counter()
    
    if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
        selected_routes = []
        total_dist = 0
        for i, var in enumerate(route_vars):
            if solver.value(var) == 1:
                selected_routes.append(unique_pool[i])
                total_dist += route_costs[i]
        return selected_routes, total_dist, end_time - start_time
    else:
        return [], 0, end_time - start_time
'''这个算法还是不够快，如何在工程上优化？当有 3000 条路线、500 个客户时，每一次遍历都在做 in 检查，
这直接触发了 30 万次 Python 列表遍历，导致生成模型极其缓慢。工业界不会这么写。工业界会把每个客户能
被哪些路线覆盖，存成一个 dict 哈希表，把查询时间从 O(N) 降到 O(1)。'''