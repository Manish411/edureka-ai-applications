"""Safe AST-based arithmetic evaluation tool (avoids Python's unsafe eval())."""

from __future__ import annotations

import ast
import operator

from langchain.tools import tool

_BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPERATORS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def safe_evaluate(expression: str) -> float | int:
    """Evaluate a basic arithmetic expression using Python's AST."""

    def _eval_node(node: ast.AST) -> float | int:
        if isinstance(node, ast.Expression):
            return _eval_node(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
            return _UNARY_OPERATORS[type(node.op)](_eval_node(node.operand))
        if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPERATORS:
            left = _eval_node(node.left)
            right = _eval_node(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 8:
                raise ValueError("Exponent is too large for this demo (max |exponent| = 8).")
            return _BINARY_OPERATORS[type(node.op)](left, right)
        raise ValueError("Only basic numeric arithmetic (+, -, *, /, //, %, **) is allowed.")

    tree = ast.parse(expression.strip(), mode="eval")
    return _eval_node(tree)


@tool
def calculate(expression: str) -> str:
    """Calculate a numeric arithmetic expression such as '122950000 * 0.02'."""
    try:
        return str(safe_evaluate(expression))
    except Exception as exc:
        return f"Calculation error: {exc}"
