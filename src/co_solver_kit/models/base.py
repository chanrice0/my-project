"""统一模型接口的“地基”：SolveResult + BaseModel + 三个小工具。

D7 的目标，是让 5 个模型长得一模一样：

    from co_solver_kit.models import get_model

    result = get_model("tsp").solve(instance)
    print(result.status, result.objective, result.solve_time, result.solution)

只要每个模型都返回 Shape 相同的 SolveResult，上层（CLI、Web、批量实验）
就再也不用关心“这个模型返回的是元组还是列表”了。
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, ClassVar

# 统一的状态词表。子类只允许返回这里面的值，多一个都不行。
VALID_STATUS = ("optimal", "feasible", "infeasible", "invalid", "unknown")

# CP-SAT 的状态名 -> 我们自己的状态名
_SAT_STATUS_MAP = {
    "OPTIMAL": "optimal",
    "FEASIBLE": "feasible",
    "INFEASIBLE": "infeasible",
    "MODEL_INVALID": "invalid",
    "UNKNOWN": "unknown",
}


@dataclass
class SolveResult:
    """所有模型统一的返回值。

    status      : "optimal" / "feasible" / "infeasible" / "invalid" / "unknown"
    objective   : 目标值；数独这种没有目标的模型填 None
    solution    : 具体解，各模型自定义（列表、二维列表、路线…）
    solve_time  : 求解耗时（秒），单位统一用秒，打印时再乘 1000 变毫秒
    model       : 模型名，方便日志和 JSON 输出
    """

    status: str
    objective: float | None
    solution: Any
    solve_time: float
    model: str = ""

    def is_ok(self) -> bool:
        """是否求到了可用解。"""
        return self.status in ("optimal", "feasible")

    def to_dict(self) -> dict[str, Any]:
        """转成可以 json.dumps 的字典，给 --json 输出用。"""
        return {
            "model": self.model,
            "status": self.status,
            "objective": self.objective,
            "solve_time": round(self.solve_time, 6),
            "solution": self.solution,
        }


class BaseModel(ABC):
    """所有模型的抽象基类。

    子类必须做两件事：
    1. 定义类属性 name（注册表要用它当 key）；
    2. 实现 solve(instance: dict) -> SolveResult。
    """

    name: ClassVar[str] = "base"

    @abstractmethod
    def solve(self, instance: dict[str, Any]) -> SolveResult:
        """输入一个 dict，输出一个 SolveResult。子类必须实现。"""
        raise NotImplementedError

    def __call__(self, instance: dict[str, Any]) -> SolveResult:
        """顺手支持 model(instance) 这种写法。"""
        return self.solve(instance)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r})"


def require_keys(instance: dict[str, Any], *keys: str, model: str = "") -> None:
    """检查实例里有没有必填字段，缺了就报一句人话。"""
    if not isinstance(instance, dict):
        raise TypeError(f"instance 必须是 dict，实际是 {type(instance).__name__}")

    missing = [key for key in keys if key not in instance]
    if missing:
        who = f"{model} 模型" if model else "该模型"
        raise KeyError(f"{who}缺少必填字段：{missing}（需要的字段是 {list(keys)}）")


def map_sat_status(solver: Any, status: Any) -> str:
    """把 CP-SAT 的求解状态翻译成统一状态名。"""
    return _SAT_STATUS_MAP.get(solver.status_name(status).upper(), "unknown")


def check_dist_matrix(matrix: Any) -> list[list[float]]:
    """校验距离矩阵必须是“非空方阵”，返回拷贝。"""
    if not isinstance(matrix, (list, tuple)) or len(matrix) == 0:
        raise ValueError("dist_matrix 必须是非空的二维列表（矩阵）")

    n = len(matrix)
    rows: list[list[float]] = []
    for i, row in enumerate(matrix):
        if not isinstance(row, (list, tuple)) or len(row) != n:
            got = len(row) if isinstance(row, (list, tuple)) else "不是列表"
            raise ValueError(f"dist_matrix 不是方阵：第 {i} 行应有 {n} 个数，实际是 {got}")
        rows.append(list(row))

    return rows
