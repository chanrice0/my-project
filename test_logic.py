from advanced_modeling.logic_models import (
    solve_big_m_demo,
    solve_indicator_demo,
    solve_symmetry_breaking,
)


def test_big_m():
    status, values, _ = solve_big_m_demo()
    assert status == "optimal"
    # 因为目标函数是最大化 x+y，如果 x 为真，y 必须是 10，那么 x 会取 100，y 取 10。
    assert values[0] == 100
    assert values[1] == 10

def test_indicator():
    status, values, _ = solve_indicator_demo()
    assert status == "optimal"
    assert values[0] == 100
    assert values[1] == 10

def test_symmetry_breaking():
    status, result, _ = solve_symmetry_breaking()
    assert status == "optimal"
    assert len(result) == 3 # 3 个物品都放好了