from my_project import solve_scheduling


def test_scheduling_rules():
    num_employees = 3
    num_shifts = 3
    
    schedule = solve_scheduling(num_employees, num_shifts)
    
    # 测试规则一：每个班次必须正好有 1 个人
    # 遍历每一列（班次），检查列和是否为 1
    for j in range(num_shifts):
        shift_sum = sum(schedule[i][j] for i in range(num_employees))
        assert shift_sum == 1, f"班次 {j} 的安排不合法，有 {shift_sum} 个人"

    # 测试规则二：每个员工每天最多 1 个班次
    # 遍历每一行（员工），检查行和是否 <= 1
    for i in range(num_employees):
        emp_sum = sum(schedule[i][j] for j in range(num_shifts))
        assert emp_sum <= 1, f"员工 {i} 被安排了 {emp_sum} 个班次，累坏了！"