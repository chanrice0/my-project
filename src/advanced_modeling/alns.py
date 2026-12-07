import random


def calc_dist(route: list[int], dist_matrix: list[list[int]]) -> int:
    """计算路线总距离"""
    return sum(dist_matrix[route[i]][route[i+1]] for i in range(len(route)-1))

# ================= 破坏算子 (Destroy) =================

def destroy_random(route: list[int], dist_matrix: list[list[int]], num_remove: int) -> tuple[list[int], list[int]]:
    """算子 1：随机移除。随机挑几个点抽出来。"""
    customers = route[1:-1]
    random.shuffle(customers)
    
    removed = customers[:num_remove]
    remaining = [0] + customers[num_remove:] + [0]
    return remaining, removed

def destroy_worst(route: list[int], dist_matrix: list[list[int]], num_remove: int) -> tuple[list[int], list[int]]:
    """算子 2：最差移除。找出那些绕路最远的“刺头”点，抽出来。"""
    # 计算每个点如果被删掉，能省下多少距离
    savings = []
    for i in range(1, len(route)-1):
        saving = dist_matrix[route[i-1]][route[i]] + dist_matrix[route[i]][route[i+1]] - dist_matrix[route[i-1]][route[i+1]]
        savings.append((saving, route[i]))
        
    # 按省下的距离从大到小排序
    savings.sort(key=lambda x: x[0], reverse=True)
    removed = [node for _, node in savings[:num_remove]]
    
    remaining = [node for node in route if node not in removed]
    return remaining, removed


# ================= 修复算子 (Repair) =================

def repair_greedy(partial_route: list[int], removed: list[int], dist_matrix: list[list[int]]) -> list[int]:
    """算子 1：贪心插入。每次找一个能插进去成本最低的位置。"""
    current_route = partial_route[:]
    for node in removed:
        best_cost = float('inf')
        best_idx = -1
        # 尝试插到每一条边中间
        for i in range(len(current_route)-1):
            cost = dist_matrix[current_route[i]][node] + dist_matrix[node][current_route[i+1]] - dist_matrix[current_route[i]][current_route[i+1]]
            if cost < best_cost:
                best_cost = cost
                best_idx = i
        current_route.insert(best_idx + 1, node)
    return current_route

def repair_regret(partial_route: list[int], removed: list[int], dist_matrix: list[list[int]]) -> list[int]:
    """算子 2：Regret-2 插入。不找最便宜的，找“如果不现在插，以后就会变得极贵”的点。"""
    current_route = partial_route[:]
    uninserted = removed[:]
    
    while uninserted:
        best_node = None
        best_regret = -float('inf')
        best_idx = -1
        
        for node in uninserted:
            # 算出插到每个位置的代价，挑出最小的和第二小的
            costs = []
            for i in range(len(current_route)-1):
                cost = dist_matrix[current_route[i]][node] + dist_matrix[node][current_route[i+1]] - dist_matrix[current_route[i]][current_route[i+1]]
                costs.append((cost, i))
            costs.sort(key=lambda x: x[0])
            
            # 遗憾值 = 第二小 - 最小
            regret = costs[1][0] - costs[0][0] if len(costs) > 1 else 0
            
            if regret > best_regret:
                best_regret = regret
                best_node = node
                best_idx = costs[0][1]
        
        assert best_node is not None        
        current_route.insert(best_idx + 1, best_node)
        uninserted.remove(best_node)
    return current_route


# ================= ALNS 主循环 =================

def solve_alns(initial_route: list[int], dist_matrix: list[list[int]], iterations: int = 200, remove_ratio: float = 0.2) -> list[int]:
    """ALNS 主框架：自适应地调用破坏和修复算子"""
    n = len(initial_route) - 1
    num_remove = max(1, int(n * remove_ratio)) # 每次砸碎几个点
    
    current_route = initial_route[:]
    current_dist = calc_dist(current_route, dist_matrix)
    
    best_route = current_route[:]
    best_dist = current_dist
    
    # 算子池
    destroy_ops = [destroy_random, destroy_worst]
    repair_ops = [repair_greedy, repair_regret]
    
    for _ in range(iterations):
        # 随机选一个破坏和修复算子
        d_op = random.choice(destroy_ops)
        r_op = random.choice(repair_ops)
        
        # 1. 破坏
        partial, removed = d_op(current_route, dist_matrix, num_remove)

            
        # 2. 修复
        new_route = r_op(partial, removed, dist_matrix)
        new_dist = calc_dist(new_route, dist_matrix)
        
        # 3. 接受准则（模拟退火思想：如果更好就一定要，如果变差了也以一定概率接受）
        if new_dist < current_dist or random.random() < 0.05: 
            current_route = new_route
            current_dist = new_dist
            
            if new_dist < best_dist:
                best_dist = new_dist
                best_route = new_route
                
    return best_route