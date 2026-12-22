"""Recursive-descent parser for MiniLang (Task 2).

One parse_... method per nonterminal of grammar.ebnf. The grammar's
left-recursive rules (or_expr, and_expr, additive, term) are rewritten as
loops, which keeps them left-associative. power is right-recursive in the
grammar, so parse_power calls itself for the right operand, making ^
right-associative (variant d1 = 2). comparison takes at most one operator,
so comparisons are non-associative.
"""
from .ast_nodes import (Bool, BinOp, Call, FunDef, If, Let, Max, Neg, Node,
                        Not, Num, Var)
from .errors import ParseError
from .lexer import Token, tokenize

COMPARISON_OPS = ("<", "==")
ADDITIVE_OPS = ("+", "-")
MULTIPLICATIVE_OPS = ("*", "/")

# Readable names for token kinds in "expected ..." messages.
TOKEN_NAMES = {"IDENT": "identifier", "INT": "integer"}


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    # ---- helpers ----

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        tok = self.tokens[self.pos]
        if tok.kind != "EOF":
            self.pos += 1
        return tok

    def check(self, kind: str, value: str | None = None) -> bool:
        tok = self.peek()
        return tok.kind == kind and (value is None or tok.value == value)

    def match(self, kind: str, value: str | None = None) -> bool:
        """Consume the next token if it matches; return whether it did."""
        if self.check(kind, value):
            self.advance()
            return True
        return False

    def expect(self, kind: str, value: str | None = None) -> Token:
        """Consume the next token, or raise a parse error at its position."""
        if self.check(kind, value):
            return self.advance()
        tok = self.peek()
        wanted = value if value is not None else TOKEN_NAMES.get(kind, kind.lower())
        raise ParseError(tok.line, tok.col, wanted)

    def check_op(self, ops: tuple[str, ...]) -> bool:
        tok = self.peek()
        return tok.kind == "OP" and tok.value in ops

    # ---- grammar ----

    def parse_program(self) -> Node:
        node = self.parse_expr()
        if not self.check("EOF"):   # the whole input must be one expression
            tok = self.peek()
            raise ParseError(tok.line, tok.col, "end of input")
        return node

    # expr = let_expr | fun_expr | if_expr | or_expr
    def parse_expr(self) -> Node:
        if self.check("KEYWORD", "let"):
            return self.parse_let()
        if self.check("KEYWORD", "if"):
            return self.parse_if()
        return self.parse_or()

    # let_expr = "let" IDENT "=" expr "in" expr
    # fun_expr = "let" "fun" IDENT "(" IDENT ")" "=" expr "in" expr
    # Both start with "let", so one method handles them and looks at the
    # next token ("fun" or not) to choose.
    def parse_let(self) -> Node:
        self.expect("KEYWORD", "let")
        if self.match("KEYWORD", "fun"):
            name = self.expect("IDENT").value
            self.expect("OP", "(")
            param = self.expect("IDENT").value
            self.expect("OP", ")")
            self.expect("OP", "=")
            body = self.parse_expr()
            self.expect("KEYWORD", "in")
            rest = self.parse_expr()
            return FunDef(name, param, body, rest)
        name = self.expect("IDENT").value
        self.expect("OP", "=")
        value = self.parse_expr()
        self.expect("KEYWORD", "in")
        body = self.parse_expr()
        return Let(name, value, body)

    # if_expr = "if" expr "then" expr "else" expr
    def parse_if(self) -> Node:
        self.expect("KEYWORD", "if")
        cond = self.parse_expr()
        self.expect("KEYWORD", "then")
        then_branch = self.parse_expr()
        self.expect("KEYWORD", "else")
        else_branch = self.parse_expr()
        return If(cond, then_branch, else_branch)

    # or_expr = or_expr "or" and_expr | and_expr
    # rewritten as: and_expr { "or" and_expr }
    def parse_or(self) -> Node:
        left = self.parse_and()
        while self.match("KEYWORD", "or"):
            left = BinOp("or", left, self.parse_and())
        return left

    # and_expr = and_expr "and" not_expr | not_expr
    # rewritten as: not_expr { "and" not_expr }
    def parse_and(self) -> Node:
        left = self.parse_not()
        while self.match("KEYWORD", "and"):
            left = BinOp("and", left, self.parse_not())
        return left

    # not_expr = "not" not_expr | comparison
    def parse_not(self) -> Node:
        if self.match("KEYWORD", "not"):
            return Not(self.parse_not())
        return self.parse_comparison()

    # comparison = additive ( "<" | "==" ) additive | additive
    def parse_comparison(self) -> Node:
        left = self.parse_additive()
        if self.check_op(COMPARISON_OPS):
            op = self.advance().value
            left = BinOp(op, left, self.parse_additive())
        return left

    # additive = additive ( "+" | "-" ) term | term
    # rewritten as: term { ( "+" | "-" ) term }
    def parse_additive(self) -> Node:
        left = self.parse_term()
        while self.check_op(ADDITIVE_OPS):
            op = self.advance().value
            left = BinOp(op, left, self.parse_term())
        return left

    # term = term ( "*" | "/" ) unary | unary
    # rewritten as: unary { ( "*" | "/" ) unary }
    def parse_term(self) -> Node:
        left = self.parse_unary()
        while self.check_op(MULTIPLICATIVE_OPS):
            op = self.advance().value
            left = BinOp(op, left, self.parse_unary())
        return left

    # unary = "-" unary | power   (variant d2 = 0: unary minus)
    # Sits between term and power, so -2 ^ 2 is -(2 ^ 2) = -4, while
    # -2 * 3 is (-2) * 3.
    def parse_unary(self) -> Node:
        if self.match("OP", "-"):
            return Neg(self.parse_unary())
        return self.parse_power()

    # power = atom "^" power | atom   (right recursion: right-associative)
    def parse_power(self) -> Node:
        base = self.parse_atom()
        if self.match("OP", "^"):
            return BinOp("^", base, self.parse_power())
        return base

    # atom = INT | "true" | "false" | IDENT "(" expr ")"
    #      | "max" "(" expr "," expr ")" | IDENT | "(" expr ")"
    def parse_atom(self) -> Node:
        tok = self.peek()
        if tok.kind == "INT":
            self.advance()
            return Num(int(tok.value))
        if self.match("KEYWORD", "true"):
            return Bool(True)
        if self.match("KEYWORD", "false"):
            return Bool(False)
        if self.match("KEYWORD", "max"):     # variant d1 = 2: max(e1, e2)
            self.expect("OP", "(")
            left = self.parse_expr()
            self.expect("OP", ",")
            right = self.parse_expr()
            self.expect("OP", ")")
            return Max(left, right)
        if tok.kind == "IDENT":
            self.advance()
            if self.match("OP", "("):
                arg = self.parse_expr()
                self.expect("OP", ")")
                return Call(tok.value, arg)
            return Var(tok.value)
        if self.match("OP", "("):
            inner = self.parse_expr()
            self.expect("OP", ")")
            return inner
        raise ParseError(tok.line, tok.col, "expression")


def parse(source: str) -> Node:
    return Parser(tokenize(source)).parse_program()
