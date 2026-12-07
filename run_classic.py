from my_project.classic_models import solve_facility_location, solve_min_cost_flow

if __name__ == "__main__":
    print("--- 1. 网络流演示 ---")
    start_nodes = [0, 0, 1, 1, 1, 2, 2, 3, 3]
    end_nodes =   [1, 2, 2, 3, 4, 3, 4, 4, 2]
    capacities =  [20, 30, 30, 30, 30, 30, 30, 30, 30]
    unit_costs =  [2, 4, 1, 3, 2, 1, 2, 3, 1]
    supplies =    [20, 0, -20, 0, 0]
    
    flows, cost, time_cost = solve_min_cost_flow(start_nodes, end_nodes, capacities, unit_costs, supplies)
    print(f"总费用: {cost}, 耗时: {time_cost*1000:.2f} ms")
    for f in flows:
        if f[2] > 0:
            print(f"  边 {f[0]} -> {f[1]}: 流经 {f[2]} 单位货物")

    print("\n--- 2. 选址问题演示 ---")
    num_customers = 3
    num_facilities = 2
    fixed_costs = [100, 80]
    transport_costs = [[10, 20], [15, 10], [30, 5]]
    demands = [10, 20, 15]
    
    opened, min_cost, time_cost = solve_facility_location(
        num_customers, num_facilities, fixed_costs, transport_costs, demands
    )
    print(f"最小总成本: {min_cost}, 耗时: {time_cost*1000:.2f} ms")
    print(f"仓库开启情况: {opened}")