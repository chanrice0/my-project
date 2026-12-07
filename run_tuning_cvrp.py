from advanced_modeling.tuning_cvrp import generate_instance, run_config
from ortools.constraint_solver import routing_enums_pb2  # type: ignore

if __name__ == "__main__":
    print("正在生成 200 个节点的 CVRP 算例...")
    coords, demands, matrix = generate_instance(200)

    # ---------------------------------------------------------
    # 1. 跑一个“满分答案”（120秒极限搜索）
    # ---------------------------------------------------------
    print("\n⏳ 正在跑【基准线：120秒极限搜索（设定为理论最优/满分）】...")
    best_dist, _ = run_config(
        coords, demands, matrix, 
        time_limit=120, 
        strategy=routing_enums_pb2.FirstSolutionStrategy.SAVINGS,
        metaheuristic=routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    print(f"🏆 基准线（满分距离）: {best_dist}\n")

    # ---------------------------------------------------------
    # 2. 跑一个“烂答案”（1秒默认贪心）
    # ---------------------------------------------------------
    print("⏳ 正在跑【配置 1：默认1秒贪心（只能拿20% Gap 的烂解）】...")
    bad_dist, bad_time = run_config(
        coords, demands, matrix, 
        time_limit=1, 
        strategy=routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC,
        metaheuristic=routing_enums_pb2.LocalSearchMetaheuristic.AUTOMATIC
    )
    bad_gap = (bad_dist - best_dist) / best_dist * 100
    print(f"👉 结果: 距离 = {bad_dist}, 耗时 = {bad_time:.2f}s, Gap = {bad_gap:.2f}%\n")

    # ---------------------------------------------------------
    # 3. 跑一个“调优答案”（20秒 + GLS + Savings）
    # ---------------------------------------------------------
    print("⏳ 正在跑【配置 2：极致调参（20秒 + GLS + Savings 初始解）】...")
    good_dist, good_time = run_config(
        coords, demands, matrix, 
        time_limit=20, 
        strategy=routing_enums_pb2.FirstSolutionStrategy.SAVINGS,
        metaheuristic=routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )
    good_gap = (good_dist - best_dist) / best_dist * 100
    print(f"👉 结果: 距离 = {good_dist}, 耗时 = {good_time:.2f}s, Gap = {good_gap:.2f}%\n")

    # ---------------------------------------------------------
    # 验证：把 Gap 压到 5% 以内
    # ---------------------------------------------------------
    print("=========================================")
    print(f"🎯 初始烂解 Gap: {bad_gap:.2f}%")
    print(f"🎯 调优后 Gap: {good_gap:.2f}%")
    if good_gap <= 5.0:
        print("✅ 成功！通过调参，200个节点的 Gap 被成功压到了 5% 以内！")
    else:
        print("⚠️ 虽然有了进步，但 Gap 还没压到 5% 以内，可能需要继续加时间。")
    print("=========================================")