from my_project.tsp import solve_cvrp


def test_cvrp_capacity():
    # 4个城市：0(仓库), 1, 2, 3(客户)
    # 距离矩阵
    dist_matrix = [
        [0, 10, 20, 30],
        [10, 0, 15, 25],
        [20, 15, 0, 10],
        [30, 25, 10, 0]
    ]
    # 需求量：仓库是0，客户分别是 3, 4, 5
    demands = [0, 3, 4, 5]
    capacity = 7  # 每辆车容量是 7
    num_vehicles = 2

    routes, total_dist, _ = solve_cvrp(dist_matrix, demands, capacity, num_vehicles)

    assert total_dist > 0, "总距离居然不是正数？"
    
    # 验证：每个客户必须被访问且仅访问一次
    visited = []
    for route in routes:
        visited.extend(route)
    
    # 去掉所有代表仓库的 0
    visited = [x for x in visited if x != 0]
    assert sorted(visited) == [1, 2, 3]

    # 验证：每辆车的总装载量不能超限
    for route in routes:
        route_demand = sum(demands[node] for node in route)
        assert route_demand <= capacity, f"车辆超载！总需求 {route_demand} > 容量 {capacity}"