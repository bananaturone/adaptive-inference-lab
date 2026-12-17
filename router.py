"""Offline arithmetic routing experiment with bounded verification."""
from dataclasses import dataclass
from fractions import Fraction
import ast
import operator
import math

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

@dataclass
class Result:
    answer: str
    route: str
    work: int

def evaluate(expression, exact=False):
    tree = ast.parse(expression, mode='eval')
    work = 0
    def visit(node):
        nonlocal work
        work += 1
        if work > 100:
            raise ValueError('Expression too large')
        if isinstance(node, ast.Constant) and type(node.value) is int and abs(node.value) <= 10**18:
            return Fraction(node.value) if exact else float(node.value)
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](visit(node.left), visit(node.right))
        raise ValueError('Unsupported expression')
    return visit(tree.body), work

def solve(expression, policy='adaptive'):
    if policy == 'exact':
        value, work = evaluate(expression, True)
        return Result(str(value), 'exact', work * 4)
    value, work = evaluate(expression)
    if policy == 'fast':
        return Result(str(value), 'fast', work)
    if policy != 'adaptive':
        raise ValueError('Unknown policy')
    # Conservative static certificate: integer-only expressions with small
    # intermediate magnitude bounds are exactly representable in binary64.
    def bound(node):
        if isinstance(node, ast.Constant): return abs(node.value)
        if isinstance(node.op, ast.Mult): return bound(node.left)*bound(node.right)
        if isinstance(node.op, (ast.Add, ast.Sub)): return bound(node.left)+bound(node.right)
        return math.inf
    if bound(ast.parse(expression, mode='eval').body) < 2**53 and math.isfinite(value):
        return Result(str(int(value)), 'fast', work)
    exact, extra = evaluate(expression, True)
    return Result(str(exact), 'escalated', work + extra*4)
