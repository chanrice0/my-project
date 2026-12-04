from my_project.tsp import solve_tsp_dp, solve_tsp_routing

# 准备一个 5 个城市的距离矩阵作为测试数据
DIST_MATRIX = [
    [0, 10, 15, 20, 25],
    [10, 0, 35, 25, 30],
    [15, 35, 0, 30, 20],
    [20, 25, 30, 0, 15],
    [25, 30, 20, 15, 0]
]

def test_tsp_correctness_and_consistency():
    path_dp, dist_dp, _ = solve_tsp_dp(DIST_MATRIX)
    path_rt, dist_rt, _ = solve_tsp_routing(DIST_MATRIX)

    # 1. 验证路径是否包含所有城市，并且首尾都是 0
    assert path_dp[0] == 0 and path_dp[-1] == 0
    assert path_rt[0] == 0 and path_rt[-1] == 0
    assert len(set(path_dp)) == 5
    assert len(set(path_rt)) == 5

    # 2. 验证两个版本算出的最短距离是否一致（DP 是最优解，Routing 应该也能找到最优）
    assert dist_dp == dist_rt
    
    # 3. 验证计算出的距离与路径的物理距离是否相符（防作弊）
    def calc_path_distance(path, matrix):
        return sum(matrix[path[i]][path[i+1]] for i in range(len(path)-1))
    
    assert calc_path_distance(path_dp, DIST_MATRIX) == dist_dp
    assert calc_path_distance(path_rt, DIST_MATRIX) == dist_rt