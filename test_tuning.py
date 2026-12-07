from advanced_modeling.tuning_demo import solve_tsp_with_tuning

def test_tuning():
    # 测试 1：给 1 秒钟，允许 5% 误差，用 4 个线程
    res1 = solve_tsp_with_tuning(num_cities=30, max_time=1.0, mip_gap=0.05, threads=4)
    print(f"\n[1秒限制] 耗时: {res1['time']:.2f}s, 状态: {res1['status']}, 距离: {res1['objective']}, Gap: {res1['gap']:.2f}%")
    assert res1["time"] <= 1.1 # 必须严格在 1 秒左右结束

    # 测试 2：给 5 秒钟，允许 0.1% 误差，用 8 个线程
    res2 = solve_tsp_with_tuning(num_cities=30, max_time=5.0, mip_gap=0.001, threads=8)
    print(f"[5秒限制] 耗时: {res2['time']:.2f}s, 状态: {res2['status']}, 距离: {res2['objective']}, Gap: {res2['gap']:.2f}%")
    assert res2["time"] <= 5.1