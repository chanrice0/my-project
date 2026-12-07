import time
import random
import math
from ortools.constraint_solver import routing_enums_pb2, pywrapcp  # type: ignore

# 导入你之前写好的模块 (路径根据你的实际情况调整)
from advanced_modeling.local_search import local_search, calculate_distance
from advanced_modeling.tuning_cvrp import generate_instance, run_config

def run_benchmark():
    # 记录所有结果的列表
    results = []

    print("🚀 开始跑 Benchmark (这可能需要几十秒)...")

    # ==========================================
    # 模型 1：TSP (小规模 15 城)
    # ==========================================
    num_cities = 15
    random.seed(42)
    coords = [(random.randint(0, 100), random.randint(0, 100)) for _ in range(num_cities)]
    dist_matrix = [[0]*num_cities for _ in range(num_cities)]
    for i in range(num_cities):
        for j in range(num_cities):
            if i != j:
                dist_matrix[i][j] = round(math.dist(coords[i], coords[j]))

    initial_route = list(range(num_cities)) + [0]

    # 求解器 A：手写局部搜索
    start = time.perf_counter()
    ls_route = local_search(initial_route, dist_matrix)
    ls_dist = calculate_distance(ls_route, dist_matrix)
    ls_time = time.perf_counter() - start
    results.append(("TSP", num_cities, "手写 2-opt/Or-opt", "-", ls_time, ls_dist, "0.0% (基准)"))

    # 求解器 B：OR-Tools Routing (GLS)
    start = time.perf_counter()
    manager = pywrapcp.RoutingIndexManager(num_cities, 1, 0)
    routing = pywrapcp.RoutingModel(manager)
    def dist_cb(from_idx, to_idx):
        return dist_matrix[manager.IndexToNode(from_idx)][manager.IndexToNode(to_idx)]
    transit_idx = routing.RegisterTransitCallback(dist_cb)
    routing.SetArcCostEvaluatorOfAllVehicles(transit_idx)
    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    params.time_limit.FromSeconds(1)
    sol = routing.SolveWithParameters(params)
    ort_time = time.perf_counter() - start
    if sol:
        ort_dist = int(sol.ObjectiveValue())
        gap = (ort_dist - ls_dist) / ls_dist * 100 # 拿手写的最好成绩做基准
        results.append(("TSP", num_cities, "OR-Tools GLS", "1s", ort_time, ort_dist, f"{gap:.1f}%"))


    # ==========================================
    # 模型 2：CVRP (大规模 200 节点)
    # ==========================================
    print("正在生成 200 节点 CVRP...")
    coords_cvrp, demands_cvrp, matrix_cvrp = generate_instance(200)
    num_vehicles = 15
    capacity = 50

    # 求解器 C：默认 1秒贪心
    dist_c, time_c = run_config(
        coords_cvrp, demands_cvrp, matrix_cvrp, num_vehicles, capacity,
        time_limit=1,
        strategy=routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC,
        metaheuristic=routing_enums_pb2.LocalSearchMetaheuristic.AUTOMATIC
    )

    # 求解器 D：极致调参 20秒 GLS
    dist_d, time_d = run_config(
        coords_cvrp, demands_cvrp, matrix_cvrp, num_vehicles, capacity,
        time_limit=20,
        strategy=routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC,
        metaheuristic=routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )

    # 找出 200 节点下的最好成绩作为基准
    best_cvrp_dist = min(dist_c, dist_d)

    gap_c = (dist_c - best_cvrp_dist) / best_cvrp_dist * 100
    gap_d = (dist_d - best_cvrp_dist) / best_cvrp_dist * 100

    results.append(("CVRP", 200, "OR-Tools 贪心", "1s", time_c, dist_c, f"{gap_c:.1f}%"))
    results.append(("CVRP", 200, "OR-Tools GLS", "20s", time_d, dist_d, f"{gap_d:.1f}%"))

    # ==========================================
    # 打印 Markdown 表格
    # ==========================================
    print("\n\n### 📊 组合优化模型 Benchmark 汇总表\n")
    print("| 问题模型 | 规模(节点数) | 求解器/算法 | 时间限制 | 实际耗时 | 目标值 | 相对 Gap |")
    print("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    for res in results:
        model, size, solver, t_limit, t_actual, obj, gap = res
        print(f"| {model} | {size} | {solver} | {t_limit} | {t_actual:.3f}s | {obj} | {gap} |")
    print("\n")

if __name__ == "__main__":
    run_benchmark()