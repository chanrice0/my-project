import math

from my_project.tsp import solve_cvrp_clustered


def test_cvrp_clustered():
    # 构造 4 个城市：0 是仓库，1和2在左边，3和4在右边
    coords = [(50, 50), (10, 10), (15, 15), (90, 90), (85, 85)]
    demands = [0, 5, 5, 5, 5]
    capacity = 10
    num_clusters = 2
    
    # 算距离矩阵
    matrix = [[0] * 5 for _ in range(5)]
    for i in range(5):
        for j in range(5):
            if i != j:
                dist = math.sqrt((coords[i][0]-coords[j][0])**2 + (coords[i][1]-coords[j][1])**2)
                matrix[i][j] = round(dist)
                
    routes, total_dist, _ = solve_cvrp_clustered(matrix, coords, demands, capacity, num_clusters)
    
    # 验证：所有客户都应该被访问到
    visited = []
    for route in routes:
        visited.extend(route)
    visited = [x for x in visited if x != 0]
    assert sorted(visited) == [1, 2, 3, 4]
    assert total_dist > 0