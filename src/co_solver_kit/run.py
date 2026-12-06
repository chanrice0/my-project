"""命令行入口。

用法：
    python -m co_solver_kit.run --model tsp --instance instances/tsp.json
    python -m co_solver_kit.run --model cvrp --instance instances/cvrp.json --json

退出码：
    0 = 求到了最优解或可行解
    1 = 输入有问题（文件不存在、JSON 写错、缺字段）
    2 = 求解失败（infeasible / unknown）
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from co_solver_kit.models import MODEL_REGISTRY, get_model
from co_solver_kit.models.base import SolveResult


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m co_solver_kit.run",
        description="CO Solver Kit：用一个命令跑 5 个模型",
    )
    parser.add_argument(
        "--model",
        required=True,
        choices=sorted(MODEL_REGISTRY),
        help="要跑的模型（choices 直接来自 MODEL_REGISTRY，加模型不用改这里）",
    )
    parser.add_argument("--instance", required=True, help="实例 JSON 文件的路径")
    parser.add_argument(
        "--json",
        action="store_true",
        help="以 JSON 格式输出，方便被别的程序调用",
    )
    return parser


def load_instance(path: str) -> dict:
    """读 JSON 并做基础校验，报错信息写成人能看懂的话。"""
    file = Path(path)

    if not file.exists():
        raise FileNotFoundError(f"找不到实例文件：{path}")
    if not file.is_file():
        raise ValueError(f"{path} 不是一个文件")

    text = file.read_text(encoding="utf-8")
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"{path} 不是合法 JSON：第 {exc.lineno} 行第 {exc.colno} 列，{exc.msg}"
        ) from exc

    if not isinstance(data, dict):
        raise TypeError(f"{path} 的顶层必须是 JSON 对象 {{...}}，不能是列表或数字")

    return data


def format_result(result: SolveResult) -> str:
    """人看的输出。"""
    target = "无（这是可行性问题）" if result.objective is None else result.objective
    return "\n".join(
        [
            f"模型      : {result.model}",
            f"状态      : {result.status}",
            f"目标值    : {target}",
            f"耗时      : {result.solve_time * 1000:.2f} ms",
            f"解        : {result.solution}",
        ]
    )


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        instance = load_instance(args.instance)
        result = get_model(args.model).solve(instance)
    except (FileNotFoundError, ValueError, KeyError, TypeError) as exc:
        # 这些都算“输入问题”，统一打印红色叉叉并返回 1
        print(f"❌ {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print(format_result(result))

    if not result.is_ok():
        print(f"⚠️ 没有求到可用解：status = {result.status}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
