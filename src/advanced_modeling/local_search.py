import math
import random
import time
from typing import Any

from ortools.constraint_solver import pywrapcp, routing_enums_pb2  # type: ignore

# ==========================================
# 1. 纯手工打造：2-opt 与 Or-opt 算法
# ==========================================

def calculate_distance(route: list[int], dist_matrix: list[list[int]]) -> int:
    """计算一条路线的总距离"""
    total = 0
    for i in range(len(route) - 1):
        total += dist_matrix[route[i]][route[i+1]]
    return total


def two_opt(route: list[int], dist_matrix: list[list[int]]) -> list[int]:
    """
    2-opt 算子：随机挑两条边，把中间的路径翻转（就像把一根绳子打个结再反向）。
    解决路线交叉的问题。
    """
    best_route = route[:]
    improved = True
    while improved:
        improved = False
        for i in range(1, len(best_route) - 2):
            for j in range(i + 1, len(best_route)):
                if j - i == 1: 
                    continue  # 相邻的边翻转没意义
                # 翻转 i 到 j 之间的节点
                new_route = best_route[:i] + best_route[i:j+1][::-1] + best_route[j+1:]
                if calculate_distance(new_route, dist_matrix) < calculate_distance(best_route, dist_matrix):
                    best_route = new_route
                    improved = True
                    break
            if improved:
                break
    return best_route


def or_opt(route: list[int], dist_matrix: list[list[int]]) -> list[int]:
    """
    Or-opt 算子：抽出连续的一段（长度为1, 2, 3），插到路线中其他更便宜的地方。
    解决局部拥堵的问题。
    """
    best_route = route[:]
    improved = True
    while improved:
        improved = False
        for seg_len in [1, 2, 3]:
            for i in range(1, len(best_route) - seg_len):
                segment = best_route[i:i+seg_len]
                rest_route = best_route[:i] + best_route[i+seg_len:]
                
                # 尝试把段插到 rest_route 的每一个位置
                for j in range(1, len(rest_route)):
                    new_route = rest_route[:j] + segment + rest_route[j:]
                    if calculate_distance(new_route, dist_matrix) < calculate_distance(best_route, dist_matrix):
                        best_route = new_route
                        improved = True
                        break
                if improved:
                    break
            if improved:
                break
    return best_route


def local_search(route: list[int], dist_matrix: list[list[int]], max_iterations: int = 50) -> list[int]:
    """把 2-opt 和 Or-opt 组合起来，反复互相折磨，直到没法优化为止"""
    current_route = route[:]
    for _ in range(max_iterations):
        old_dist = calculate_distance(current_route, dist_matrix)
        
        # 先用 2-opt 解开交叉
        current_route = two_opt(current_route, dist_matrix)
        # 再用 Or-opt 挪动块
        current_route = or_opt(current_route, dist_matrix)
        
        new_dist = calculate_distance(current_route, dist_matrix)
        if new_dist == old_dist:
            break  # 已经没有优化空间了（陷入局部最优）
    return current_route


# ==========================================
# 2. 跑对比实验
# ==========================================

def compare_heuristics(num_cities: int = 15) -> dict[str, Any]:
    """生成随机地图，对比三种方法：初始解、局部搜索、OR-Tools (GLS)"""
    
    # 生成随机坐标
    random.seed(42)
    coords = [(random.randint(0, 100), random.randint(0, 100)) for _ in range(num_cities)]
    coords[0] = (50, 50) # 仓库固定在中心
    
    # 计算距离矩阵
    dist_matrix = [[0]*num_cities for _ in range(num_cities)]
    for i in range(num_cities):
        for j in range(num_cities):
            if i != j:
                dist_matrix[i][j] = round(math.dist(coords[i], coords[j]))

    # --- 方法 A：最烂的初始解（直接按顺序走） ---
    start = time.perf_counter()
    initial_route = list(range(num_cities)) + [0] # 0->1->2...->0
    initial_dist = calculate_distance(initial_route, dist_matrix)
    time_initial = time.perf_counter() - start

    # --- 方法 B：我们自己写的 2-opt + Or-opt ---
    start = time.perf_counter()
    ls_route = local_search(initial_route, dist_matrix)
    ls_dist = calculate_distance(ls_route, dist_matrix)
    time_ls = time.perf_counter() - start

    # --- 方法 C：OR-Tools 的 Guided Local Search (GLS) ---
    start = time.perf_counter()
    manager = pywrapcp.RoutingIndexManager(num_cities, 1, 0)
    routing = pywrapcp.RoutingModel(manager)
    
    def distance_callback(from_index, to_index):
        return dist_matrix[manager.IndexToNode(from_index)][manager.IndexToNode(to_index)]

    transit_callback_index = routing.RegisterTransitCallback(distance_callback)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_callback_index)

    search_parameters = pywrapcp.DefaultRoutingSearchParameters()
    search_parameters.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    search_parameters.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    search_parameters.time_limit.FromSeconds(1) # 给 OR-Tools 1秒钟时间
    
    solution = routing.SolveWithParameters(search_parameters)
    time_gls = time.perf_counter() - start
    
    if solution:
        gls_dist = int(solution.ObjectiveValue())
    else:
        gls_dist = -1

    return {
        "initial_dist": initial_dist,
        "initial_time": time_initial,
        "ls_dist": ls_dist,
        "ls_time": time_ls,
        "gls_dist": gls_dist,
        "gls_time": time_gls,
        "initial_route": initial_route,
        "ls_route": ls_route
    }