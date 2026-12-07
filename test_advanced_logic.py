from advanced_modeling.advanced_logic import (
    solve_logical_constraints,
    solve_piecewise_linear,
    solve_relaxation_bounds,
)


def test_piecewise():
    status, result, _ = solve_piecewise_linear()
    assert status == "optimal"
    assert result["x"] == 15
    # 算一算：10个*10元 + 5个*8元 = 100 + 40 = 140
    assert result["cost"] == 140

def test_logic():
    status, result, _ = solve_logical_constraints()
    assert status == "optimal"
    # B 必须 >= A + 2
    assert result["B"] >= result["A"] + 2
    # 互斥条件：A 和 C 的差值必须 >= 3 或 >= 4
    assert abs(result["A"] - result["C"]) >= 3

def test_bounds():
    status, result, _ = solve_relaxation_bounds()
    assert status == "optimal"
    assert result["value"] >= 50