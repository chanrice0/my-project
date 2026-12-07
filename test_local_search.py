from advanced_modeling.local_search import compare_heuristics


def test_local_search_performance():
    results = compare_heuristics(num_cities=15)
    
    # 验证 1：局部搜索的结果必须比随便乱走的初始解要好
    assert results["ls_dist"] <= results["initial_dist"]
    
    # 验证 2：OR-Tools 和 手写局部搜索，都应该比初始解好很多
    # 不要强行对比它们俩谁更好，因为对于小规模问题，手写搜索往往瞬间秒杀
    assert results["ls_dist"] < results["initial_dist"] * 0.8
    assert results["gls_dist"] < results["initial_dist"] * 0.8
    
    # 验证 3：路线必须首尾相连且包含所有城市
    route = results["ls_route"]
    assert route[0] == 0 and route[-1] == 0
    assert len(set(route)) == 15