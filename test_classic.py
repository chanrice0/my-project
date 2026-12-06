from my_project.classic_models import solve_facility_location, solve_min_cost_flow


def test_min_cost_flow():
    # 0是发货地，1是中转，2是收货地
    start_nodes = [0, 0, 1, 1, 1, 2, 2, 3, 3]
    end_nodes =   [1, 2, 2, 3, 4, 3, 4, 4, 2]
    capacities =  [20, 30, 30, 30, 30, 30, 30, 30, 30]
    unit_costs =  [2, 4, 1, 3, 2, 1, 2, 3, 1]
    supplies =    [20, 0, -20, 0, 0] # 节点0发20，节点2收20
    
    flows, cost, _ = solve_min_cost_flow(start_nodes, end_nodes, capacities, unit_costs, supplies)
    assert cost > 0
    assert len(flows) == 9

def test_facility_location():
    # 3个客户，2个备选仓库
    num_customers = 3
    num_facilities = 2
    fixed_costs = [100, 80]
    transport_costs = [
        [10, 20],
        [15, 10],
        [30, 5]
    ]
    demands = [10, 20, 15]

    opened, min_cost, _ = solve_facility_location(
        num_customers, num_facilities, fixed_costs, transport_costs, demands
    )
    
    assert len(opened) == 2
    assert min_cost > 0
    assert any(opened) # 至少开一个仓库