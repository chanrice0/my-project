import random
import math
import matplotlib.pyplot as plt
from my_project.tsp import solve_cvrp

def generate_random_cvrp(n_customers: int):
    coords = [(50, 50)] # 仓库固定在中心 (50, 50)
    for _ in range(n_customers):
        coords.append((random.randint(0, 100), random.randint(0, 100)))
        
    # 需求随机 1-5
    demands = [0] + [random.randint(1, 5) for _ in range(n_customers)]
    
    # 计算距离矩阵
    matrix = [[0] * len(coords) for _ in range(len(coords))]
    for i in range(len(coords)):
        for j in range(len(coords)):
            if i != j:
                dist = math.sqrt((coords[i][0] - coords[j][0])**2 + (coords[i][1] - coords[j][1])**2)
                matrix[i][j] = int(round(dist))
                
    return coords, demands, matrix

if __name__ == "__main__":
    N_CUSTOMERS = 15
    NUM_VEHICLES = 5
    CAPACITY =  30 
    
    coords, demands, matrix = generate_random_cvrp(N_CUSTOMERS)
    
    routes, total_dist, time_cost = solve_cvrp(matrix, demands, CAPACITY, NUM_VEHICLES)
    
    print(f"总距离: {total_dist}, 耗时: {time_cost*1000:.2f} ms")
    for i, route in enumerate(routes):
        if len(route) > 2: # 只有走了客户才打印
            print(f"车辆 {i}: {route}")
            
    # 画图
    plt.figure(figsize=(10, 8))
    
    # 画所有点和需求
    for i, (x, y) in enumerate(coords):
        if i == 0:
            plt.plot(x, y, marker='s', color='red', markersize=15, label='Depot (0)')
        else:
            plt.plot(x, y, marker='o', color='black', markersize=8)
            plt.text(x + 1, y + 1, f"{i}\n(d:{demands[i]})", fontsize=9, color='darkblue')
            
    # 定义不同车辆的颜色
    colors = ['blue', 'green', 'orange', 'purple', 'cyan']
    
    # 画出每辆车的路线
    for v_id, route in enumerate(routes):
        if len(route) <= 2: # 如果只包含 0 -> 0，说明这车没派出去
            continue
        
        x_route = [coords[node][0] for node in route]
        y_route = [coords[node][1] for node in route]
        
        color = colors[v_id % len(colors)]
        plt.plot(x_route, y_route, marker='o', linestyle='-', color=color, 
                 linewidth=2, alpha=0.7, label=f'Vehicle {v_id} (Load: {sum(demands[node] for node in route)})')
        
    plt.title(f"CVRP Route (Customers: {N_CUSTOMERS}, Vehicles: {NUM_VEHICLES}, Capacity: {CAPACITY})\nTotal Dist: {total_dist}, Time: {time_cost*1000:.2f}ms")
    plt.legend()
    plt.grid(True, linestyle='--', alpha=0.6)
    plt.show()