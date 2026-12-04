from my_project import solve_knapsack


def test_knapsack_basic():
    # 测试数据：重量、价值、容量
    weights = [2, 3, 4, 5]
    values = [3, 4, 5, 6]
    capacity = 5

    # 最优解应该是：拿重量为 2(价值3) 和 3(价值4) 的物品，总重量 5，总价值 7
    max_value = solve_knapsack(weights, values, capacity)
    
    assert max_value == 7

def test_knapsack_empty():
    # 容量为 0，啥也装不下
    max_value = solve_knapsack([1, 2], [10, 20], 0)
    assert max_value == 0