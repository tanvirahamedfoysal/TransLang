from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

from translang.common.source import SourceSpan


class ValueType(Enum):
    INT = "int"
    FLOAT = "float"
    STRING = "string"
    BOOL = "bool"


@dataclass(slots=True)
class Node:
    span: SourceSpan


@dataclass(slots=True)
class Expr(Node):
    inferred_type: ValueType | None = field(default=None, init=False)


@dataclass(slots=True)
class LiteralExpr(Expr):
    value: int | float | str | bool
    value_type: ValueType


@dataclass(slots=True)
class NameExpr(Expr):
    name: str


@dataclass(slots=True)
class UnaryExpr(Expr):
    operator: str
    operand: Expr


@dataclass(slots=True)
class BinaryExpr(Expr):
    left: Expr
    operator: str
    right: Expr


@dataclass(slots=True)
class CallExpr(Expr):
    callee: str
    arguments: list[Expr]


@dataclass(slots=True)
class FormattedStringExpr(Expr):
    parts: list[str | Expr]


@dataclass(slots=True)
class Statement(Node):
    pass


@dataclass(slots=True)
class VariableDecl(Statement):
    name: str
    declared_type: ValueType
    initializer: Expr
    mutable: bool


@dataclass(slots=True)
class Assignment(Statement):
    name: str
    value: Expr
    operator: str = "="


@dataclass(slots=True)
class ExpressionStmt(Statement):
    expression: Expr


@dataclass(slots=True)
class IfStmt(Statement):
    condition: Expr
    then_branch: Block
    else_branch: Block | None


@dataclass(slots=True)
class WhileStmt(Statement):
    condition: Expr
    body: Block


@dataclass(slots=True)
class ForStmt(Statement):
    variable: str
    start: Expr
    end: Expr
    inclusive: bool
    body: Block


@dataclass(slots=True)
class BreakStmt(Statement):
    pass


@dataclass(slots=True)
class ContinueStmt(Statement):
    pass


@dataclass(slots=True)
class ReturnStmt(Statement):
    value: Expr | None


@dataclass(slots=True)
class Block(Statement):
    statements: list[Statement]


@dataclass(frozen=True, slots=True)
class Parameter:
    name: str
    parameter_type: ValueType
    span: SourceSpan


@dataclass(slots=True)
class FunctionDecl(Node):
    name: str
    parameters: list[Parameter]
    return_type: ValueType | None
    body: Block


@dataclass(slots=True)
class Program(Node):
    functions: list[FunctionDecl]
