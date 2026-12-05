import math
import random

import matplotlib.pyplot as plt

from my_project.tsp import solve_cvrp_column_generation_simplified


def generate_massive_cvrp(n_customers: int):
    """生成大规模客户点"""
    # 仓库在中心 (50, 50)，客户随机分布在 0-100 的平面
    coords = [(50, 50)]
    for _ in range(n_customers):
        coords.append((random.randint(0, 100), random.randint(0, 100)))
    
    # 每个客户需求 1-5
    demands = [0] + [random.randint(1, 5) for _ in range(n_customers)]
    
    print("正在计算距离矩阵...")
    matrix = [[0] * len(coords) for _ in range(len(coords))]
    for i in range(len(coords)):
        for j in range(len(coords)):
            if i != j:
                dist = math.sqrt((coords[i][0] - coords[j][0])**2 + (coords[i][1] - coords[j][1])**2)
                matrix[i][j] = round(dist)
    return coords, demands, matrix

if __name__ == "__main__":
    N_CUSTOMERS = 500  # 直接上 500 个点！
    CAPACITY = 50
    NUM_VEHICLES = 40  # 需要多辆车来分摊
    POOL_SIZE = 3000   # 生成 3000 条候选路线
    
    coords, demands, matrix = generate_massive_cvrp(N_CUSTOMERS)
    total_demand = sum(demands)
    
    print("\n=== 大规模 CVRP (列生成思想) ===")
    print(f"客户数: {N_CUSTOMERS}, 车辆数: {NUM_VEHICLES}, 总需求: {total_demand}, 单车容量: {CAPACITY}")
    
    # 求解
    print("\n开始生成路线池并挑选...")
    routes, total_dist, time_cost = solve_cvrp_column_generation_simplified(
        matrix, demands, CAPACITY, NUM_VEHICLES, pool_size=POOL_SIZE
    )
    
    if not routes:
        print("❌ 求解失败，可以尝试调大车辆数或者增大容量。")
    else:
        print("\n✅ 求解成功！")
        print(f"实际使用车辆: {len(routes)} 辆")
        print(f"总距离: {total_dist}")
        print(f"耗时: {time_cost:.2f} 秒 (包含生成路线池和 CP-SAT 挑选)")
        
        # 画图（为了防止点太密看不清，我们将线条调细，透明度调高）
        plt.figure(figsize=(14, 12))
        
        # 画仓库
        plt.plot(coords[0][0], coords[0][1], marker='s', color='red', markersize=15, label='Depot')
        
        # 画客户点（不标注编号了，太挤）
        for i in range(1, len(coords)):
            plt.plot(coords[i][0], coords[i][1], marker='o', color='black', markersize=3, alpha=0.5)
            
        # 画路线
        colors = ['blue', 'green', 'orange', 'purple', 'cyan', 'magenta', 'yellow', 'brown', 'pink', 'gray']
        for v_id, route in enumerate(routes):
            x_route = [coords[node][0] for node in route]
            y_route = [coords[node][1] for node in route]
            color = colors[v_id % len(colors)]
            plt.plot(x_route, y_route, linestyle='-', color=color, linewidth=1, alpha=0.5)
            
        plt.title(f"Massive CVRP (Column Generation)\nCustomers: {N_CUSTOMERS}, Vehicles: {len(routes)}, Dist: {total_dist}, Time: {time_cost:.1f}s")
        plt.grid(True, linestyle='--', alpha=0.3)
        plt.show()