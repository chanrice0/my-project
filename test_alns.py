import math
import random

from advanced_modeling.alns import calc_dist, solve_alns


def test_alns_performance():
    # 生成 30 个城市的随机算例
    random.seed(42)
    n = 30
    coords = [(random.randint(0, 100), random.randint(0, 100)) for _ in range(n)]
    coords[0] = (50, 50)
    
    dist_matrix = [[0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                dist_matrix[i][j] = round(math.dist(coords[i], coords[j]))

    # 随便弄个初始解（按顺序走）
    initial_route = list(range(n)) + [0]
    initial_dist = calc_dist(initial_route, dist_matrix)
    
    # 跑 ALNS
    best_route = solve_alns(initial_route, dist_matrix, iterations=100)
    best_dist = calc_dist(best_route, dist_matrix)
    
    # 验证：ALNS 的结果必须比乱走的初始解好很多
    assert best_dist < initial_dist * 0.7
    # 验证：路线完整
    assert best_route[0] == 0 and best_route[-1] == 0
    assert len(set(best_route)) == n