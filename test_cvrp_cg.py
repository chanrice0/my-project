from my_project.tsp import solve_cvrp_column_generation_simplified


def test_cg_simplified():
    # 5 个城市，仓库是 0
    dist_matrix = [
        [0, 10, 20, 30, 40],
        [10, 0, 15, 25, 35],
        [20, 15, 0, 10, 20],
        [30, 25, 10, 0, 10],
        [40, 35, 20, 10, 0]
    ]
    demands = [0, 5, 5, 5, 5]
    capacity = 10
    num_vehicles = 3

    routes, total_dist, _ = solve_cvrp_column_generation_simplified(
        dist_matrix, demands, capacity, num_vehicles, pool_size=100
    )
    
    # 验证：每个客户都被包含在选中的路线里
    visited = []
    for r in routes:
        visited.extend(r)
    visited = [x for x in visited if x != 0]
    assert sorted(visited) == [1, 2, 3, 4]
    assert total_dist > 0