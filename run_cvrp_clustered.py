import math
import random

import matplotlib.pyplot as plt

from my_project.tsp import solve_cvrp_clustered


def generate_large_cvrp(n_customers: int):
    coords = [(50, 50)]
    for _ in range(n_customers):
        coords.append((random.randint(0, 100), random.randint(0, 100)))
    demands = [0] + [random.randint(1, 5) for _ in range(n_customers)]
    matrix = [[0] * len(coords) for _ in range(len(coords))]
    for i in range(len(coords)):
        for j in range(len(coords)):
            if i != j:
                dist = math.sqrt((coords[i][0] - coords[j][0])**2 + (coords[i][1] - coords[j][1])**2)
                matrix[i][j] = round(dist)
    return coords, demands, matrix

if __name__ == "__main__":
    N_CUSTOMERS = 100
    NUM_CLUSTERS = 5
    CAPACITY = 50
    
    coords, demands, matrix = generate_large_cvrp(N_CUSTOMERS)
    
    print(f"开始聚类求解，{N_CUSTOMERS} 个客户，分 {NUM_CLUSTERS} 个区...")
    routes, total_dist, time_cost = solve_cvrp_clustered(matrix, coords, demands, CAPACITY, NUM_CLUSTERS)
    
    print(f"总距离: {total_dist}, 耗时: {time_cost*1000:.2f} ms")


    # ==================== 下面是画图逻辑 ====================
    plt.figure(figsize=(10, 8))
    
    # 1. 画出仓库和所有客户点
    for i, (x, y) in enumerate(coords):
        if i == 0:
            # 仓库用红色方块
            plt.plot(x, y, marker='s', color='red', markersize=15, label='Depot (0)')
        else:
            # 客户用黑色圆点
            plt.plot(x, y, marker='o', color='black', markersize=6)
            
    # 2. 准备一些颜色给不同的路线用
    colors = ['blue', 'green', 'orange', 'purple', 'cyan', 'magenta', 'yellow', 'brown']
    
    # 3. 遍历求解出来的每一条路线，画线
    for v_id, route in enumerate(routes):
        if len(route) <= 2: # 如果路线只有仓库(0) -> 仓库(0)，说明这辆车没被派出去
            continue
        
        # 根据路线的节点序号，取出实际的坐标点
        x_route = [coords[node][0] for node in route]
        y_route = [coords[node][1] for node in route]
        
        # 选一个颜色
        color = colors[v_id % len(colors)]
        
        # 计算这辆车装了多少货，为了在图例中显示
        current_load = sum(demands[node] for node in route)
        
        # 画线
        plt.plot(x_route, y_route, marker='o', linestyle='-', color=color, 
                    linewidth=2, alpha=0.7, label=f'Vehicle {v_id+1} (Load: {current_load})')
        
    # 4. 设置图表的标题、图例和网格
    plt.title(f"Clustered CVRP (Customers: {N_CUSTOMERS}, Clusters: {NUM_CLUSTERS})\nTotal Dist: {total_dist}, Time: {time_cost*1000:.2f}ms")
    plt.legend(loc='upper right', fontsize='small')
    plt.grid(True, linestyle='--', alpha=0.5)
    
    # 5. 弹窗显示图片
    plt.show()
    
   