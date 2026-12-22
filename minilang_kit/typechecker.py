"""Type checker for MiniLang (Task 3).

env is the inherited attribute (name -> type), type_of returns the
synthesised type.
"""
from .ast_nodes import (BinOp, Bool, Call, FunDef, If, Let, Max, Neg, Node,
                        Not, Num, Var)
from .errors import TypeCheckError

INT, BOOL, FUN = "int", "bool", "int -> int"

ARITH = {"+", "-", "*", "/", "^"}
COMPARE = {"<", "=="}
LOGICAL = {"and", "or"}


def type_of(node: Node, env: dict[str, str]) -> str:
    if isinstance(node, Num):
        return INT
    if isinstance(node, Bool):
        return BOOL
    if isinstance(node, Var):
        if node.name not in env:
            raise TypeCheckError(f"undeclared variable '{node.name}'")
        return env[node.name]
    if isinstance(node, BinOp):
        left = type_of(node.left, env)
        right = type_of(node.right, env)
        if node.op in ARITH:
            want, result = INT, INT
        elif node.op in COMPARE:
            want, result = INT, BOOL
        elif node.op in LOGICAL:
            want, result = BOOL, BOOL
        else:
            raise TypeCheckError(f"unknown operator '{node.op}'")
        if left != want:
            raise TypeCheckError(
                f"left operand of '{node.op}' must be {want}, got {left}")
        if right != want:
            raise TypeCheckError(
                f"right operand of '{node.op}' must be {want}, got {right}")
        return result
    if isinstance(node, Not):
        t = type_of(node.expr, env)
        if t != BOOL:
            raise TypeCheckError(f"operand of 'not' must be bool, got {t}")
        return BOOL
    if isinstance(node, Neg):
        t = type_of(node.expr, env)
        if t != INT:
            raise TypeCheckError(f"operand of unary minus must be int, got {t}")
        return INT
    if isinstance(node, Max):
        left = type_of(node.left, env)
        right = type_of(node.right, env)
        if left != INT:
            raise TypeCheckError(f"first argument of max must be int, got {left}")
        if right != INT:
            raise TypeCheckError(f"second argument of max must be int, got {right}")
        return INT
    if isinstance(node, Let):
        value_type = type_of(node.value, env)
        inner = dict(env)
        inner[node.name] = value_type
        return type_of(node.body, inner)
    if isinstance(node, If):
        cond = type_of(node.cond, env)
        if cond != BOOL:
            raise TypeCheckError(f"if condition must be bool, got {cond}")
        then_type = type_of(node.then_branch, env)
        else_type = type_of(node.else_branch, env)
        if then_type != else_type:
            raise TypeCheckError(
                f"if branches have different types: {then_type} and {else_type}")
        return then_type
    if isinstance(node, FunDef):
        body_env = dict(env)
        body_env[node.param] = INT     # no recursion, f not in body env
        body_type = type_of(node.body, body_env)
        if body_type != INT:
            raise TypeCheckError(
                f"function '{node.name}' body must be int, got {body_type}")
        inner = dict(env)
        inner[node.name] = FUN
        return type_of(node.rest, inner)
    if isinstance(node, Call):
        if node.name not in env:
            raise TypeCheckError(f"undeclared function '{node.name}'")
        if env[node.name] != FUN:
            raise TypeCheckError(f"'{node.name}' is not a function")
        arg = type_of(node.arg, env)
        if arg != INT:
            raise TypeCheckError(
                f"function '{node.name}' expects an int argument, got {arg}")
        return INT
    raise TypeCheckError("unknown syntax tree node")


def check(node: Node) -> str:
    return type_of(node, {})
