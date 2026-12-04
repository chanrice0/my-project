from my_project import solve_sudoku


def test_sudoku_solver():
    puzzle = [
        [5, 3, 0, 0, 7, 0, 0, 0, 0],
        [6, 0, 0, 1, 9, 5, 0, 0, 0],
        [0, 9, 8, 0, 0, 0, 0, 6, 0],
        [8, 0, 0, 0, 6, 0, 0, 0, 3],
        [4, 0, 0, 8, 0, 3, 0, 0, 1],
        [7, 0, 0, 0, 2, 0, 0, 0, 6],
        [0, 6, 0, 0, 0, 0, 2, 8, 0],
        [0, 0, 0, 4, 1, 9, 0, 0, 5],
        [0, 0, 0, 0, 8, 0, 0, 7, 9]
    ]
    
    solution = solve_sudoku(puzzle)
    
    # 断言：必须得有解
    assert solution is not None
    
    # 断言：第一行必须符合预期结果
    assert solution[0] == [5, 3, 4, 6, 7, 8, 9, 1, 2]
    
    # 断言：不能改变题目原有的数字
    for i in range(9):
        for j in range(9):
            if puzzle[i][j] != 0:
                assert solution[i][j] == puzzle[i][j]