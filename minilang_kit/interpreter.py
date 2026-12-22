"""Interpreter for MiniLang (Task 4).

scope is 'static' or 'dynamic'. Division rounds toward zero. A division by
zero or a negative exponent raises RuntimeErrorML.
"""
from dataclasses import dataclass

from .ast_nodes import (BinOp, Bool, Call, FunDef, If, Let, Max, Neg, Node,
                        Not, Num, Var)
from .errors import RuntimeErrorML


@dataclass
class Closure:
    param: str
    body: Node
    env: dict          # environment where the function was defined


def evaluate(node: Node, env: dict, scope: str):
    if isinstance(node, Num):
        return node.value
    if isinstance(node, Bool):
        return node.value
    if isinstance(node, Var):
        if node.name not in env:
            raise RuntimeErrorML(f"unbound variable '{node.name}'")
        return env[node.name]
    if isinstance(node, BinOp):
        a = evaluate(node.left, env, scope)
        b = evaluate(node.right, env, scope)
        op = node.op
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            if b == 0:
                raise RuntimeErrorML("division by zero")
            q = abs(a) // abs(b)
            return -q if (a < 0) != (b < 0) else q
        if op == "^":
            if b < 0:
                raise RuntimeErrorML("negative exponent")
            return a ** b
        if op == "<":
            return a < b
        if op == "==":
            return a == b
        if op == "and":
            return a and b
        if op == "or":
            return a or b
        raise RuntimeErrorML(f"unknown operator '{op}'")
    if isinstance(node, Not):
        return not evaluate(node.expr, env, scope)
    if isinstance(node, Neg):
        return -evaluate(node.expr, env, scope)
    if isinstance(node, Max):
        return max(evaluate(node.left, env, scope),
                   evaluate(node.right, env, scope))
    if isinstance(node, Let):
        inner = dict(env)
        inner[node.name] = evaluate(node.value, env, scope)
        return evaluate(node.body, inner, scope)
    if isinstance(node, If):
        if evaluate(node.cond, env, scope):
            return evaluate(node.then_branch, env, scope)
        return evaluate(node.else_branch, env, scope)
    if isinstance(node, FunDef):
        inner = dict(env)
        inner[node.name] = Closure(node.param, node.body, dict(env))
        return evaluate(node.rest, inner, scope)
    if isinstance(node, Call):
        if node.name not in env:
            raise RuntimeErrorML(f"unbound function '{node.name}'")
        fn = env[node.name]
        if not isinstance(fn, Closure):
            raise RuntimeErrorML(f"'{node.name}' is not a function")
        arg = evaluate(node.arg, env, scope)
        # static uses the closure env, dynamic uses the caller env
        call_env = dict(fn.env) if scope == "static" else dict(env)
        call_env[fn.param] = arg
        return evaluate(fn.body, call_env, scope)
    raise RuntimeErrorML("unknown syntax tree node")


def format_value(value) -> str:
    """Print values as required: 7, true or false."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)
