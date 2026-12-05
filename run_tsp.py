import random

from my_project.tsp import solve_tsp_dp, solve_tsp_routing


def generate_random_matrix(n: int) -> list[list[int]]:
    """生成一个对称的随机距离矩阵"""
    matrix = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            dist = random.randint(10, 100)
            matrix[i][j] = dist
            matrix[j][i] = dist
    return matrix

if __name__ == "__main__":
    # 生成 11 个城市的数据（12 是一个临界点，DP 会比较慢）
    N_CITIES = 11
    matrix = generate_random_matrix(N_CITIES)
    
    print(f"--- 开始 TSP 求解，城市数量: {N_CITIES} ---\n")

    # 1. 跑 DP
    path_dp, dist_dp, time_dp = solve_tsp_dp(matrix)
    print("【DP 版本】")
    print(f"最短距离: {dist_dp}")
    print(f"耗时: {time_dp * 1000:.2f} 毫秒\n")

    # 2. 跑 OR-Tools Routing
    path_rt, dist_rt, time_rt = solve_tsp_routing(matrix)
    print("【OR-Tools 版本】")
    print(f"最短距离: {dist_rt}")
    print(f"耗时: {time_rt * 1000:.2f} 毫秒\n")

    if dist_dp == dist_rt:
        print("✅ 两个版本的结果完全一致！OR-Tools 找到了全局最优解。")
    else:
        print("⚠️ 结果不一致！OR-Tools 可能陷入了局部最优（对于 11 个城市不应该发生）。")