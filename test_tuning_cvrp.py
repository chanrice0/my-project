from advanced_modeling.tuning_cvrp import solve_cvrp_tuning

def test_tuning_effect():
    # 跑默认配置
    ub1, gap1, _ = solve_cvrp_tuning(False)
    # 跑优化配置
    ub2, gap2, _ = solve_cvrp_tuning(True)

    print(f"\n默认Gap: {gap1:.2f}%, 优化后Gap: {gap2:.2f}%")
    
    # 验证：优化后的距离绝对比默认配置短（Gap更小）
    assert ub2 < ub1
    # 验证：优化后的 Gap 要在可接受范围内（这里根据粗估下界做个断言）
    assert gap2 < gap1