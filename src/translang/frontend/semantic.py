from __future__ import annotations

from translang.common.errors import SemanticError, TypeCheckError
from translang.frontend import ast
from translang.frontend.scope import Scope
from translang.frontend.symbol_table import (
    FunctionSignature,
    Symbol,
    SymbolKind,
)


_NUMERIC_TYPES = {ast.ValueType.INT, ast.ValueType.FLOAT}
_BUILTIN_NAMES = {"int", "float", "print"}


class SemanticAnalyzer:
    def __init__(self) -> None:
        self.functions: dict[str, FunctionSignature] = {}
        self.scope = Scope()
        self.current_function: ast.FunctionDecl | None = None
        self.loop_depth = 0

    def analyze(self, program: ast.Program) -> ast.Program:
        self._register_functions(program)
        main_function = self.functions.get("main")
        if main_function is None:
            raise SemanticError("program must define exactly one 'main' function")
        if main_function.parameter_types or main_function.return_type is not None:
            raise SemanticError(
                "'main' must have signature fn main() with no return type",
                main_function.declaration.start,
            )

        for function in program.functions:
            self._analyze_function(function)
        return program

    def _register_functions(self, program: ast.Program) -> None:
        for function in program.functions:
            if function.name in _BUILTIN_NAMES:
                raise SemanticError(
                    f"function name {function.name!r} is reserved",
                    function.span.start,
                )
            if function.name in self.functions:
                raise SemanticError(
                    f"function {function.name!r} is already declared",
                    function.span.start,
                )
            if function.name == "main":
                return_type = function.return_type
            else:
                if function.return_type is None:
                    raise SemanticError(
                        f"function {function.name!r} requires a return type",
                        function.span.start,
                    )
                return_type = function.return_type
            self.functions[function.name] = FunctionSignature(
                function.name,
                tuple(parameter.parameter_type for parameter in function.parameters),
                return_type,
                function.span,
            )

    def _analyze_function(self, function: ast.FunctionDecl) -> None:
        self.current_function = function
        self.scope = Scope()
        for parameter in function.parameters:
            symbol = Symbol(
                parameter.name,
                parameter.parameter_type,
                True,
                SymbolKind.PARAMETER,
                parameter.span,
            )
            if not self.scope.define(symbol):
                raise SemanticError(
                    f"duplicate parameter {parameter.name!r}",
                    parameter.span.start,
                )

        for statement in function.body.statements:
            self._statement(statement)

        if function.return_type is not None and not self._block_returns(function.body):
            raise SemanticError(
                f"function {function.name!r} may finish without returning "
                f"{function.return_type.value}",
                function.span.start,
            )
        self.current_function = None

    def _statement(self, statement: ast.Statement) -> None:
        if isinstance(statement, ast.VariableDecl):
            value_type = self._expression(statement.initializer)
            self._require_same_type(
                statement.declared_type,
                value_type,
                statement.initializer,
                f"initializer for {statement.name!r}",
            )
            kind = (
                SymbolKind.VARIABLE if statement.mutable else SymbolKind.CONSTANT
            )
            symbol = Symbol(
                statement.name,
                statement.declared_type,
                statement.mutable,
                kind,
                statement.span,
            )
            if not self.scope.define(symbol):
                raise SemanticError(
                    f"{statement.name!r} is already declared in this scope",
                    statement.span.start,
                )
            return

        if isinstance(statement, ast.Assignment):
            symbol = self.scope.resolve(statement.name)
            if symbol is None:
                raise SemanticError(
                    f"undefined variable {statement.name!r}", statement.span.start
                )
            if not symbol.mutable:
                raise SemanticError(
                    f"cannot assign to constant {statement.name!r}",
                    statement.span.start,
                )
            value_type = self._expression(statement.value)
            if statement.operator == "=":
                self._require_same_type(
                    symbol.value_type,
                    value_type,
                    statement.value,
                    f"assignment to {statement.name!r}",
                )
            else:
                operation = statement.operator[0]
                binary = ast.BinaryExpr(
                    statement.span,
                    ast.NameExpr(statement.span, statement.name),
                    operation,
                    statement.value,
                )
                self._binary_type(binary, symbol.value_type, value_type)
            return

        if isinstance(statement, ast.ExpressionStmt):
            expression = statement.expression
            if not isinstance(expression, ast.CallExpr) or expression.callee != "print":
                raise SemanticError(
                    "only print(...) may be used as an expression statement",
                    statement.span.start,
                )
            self._call(expression, statement_context=True)
            return

        if isinstance(statement, ast.Block):
            previous_scope = self.scope
            self.scope = Scope(previous_scope)
            for child in statement.statements:
                self._statement(child)
            self.scope = previous_scope
            return

        if isinstance(statement, ast.IfStmt):
            condition_type = self._expression(statement.condition)
            self._require_same_type(
                ast.ValueType.BOOL, condition_type, statement.condition, "if condition"
            )
            self._statement(statement.then_branch)
            if statement.else_branch is not None:
                self._statement(statement.else_branch)
            return

        if isinstance(statement, ast.WhileStmt):
            condition_type = self._expression(statement.condition)
            self._require_same_type(
                ast.ValueType.BOOL,
                condition_type,
                statement.condition,
                "while condition",
            )
            self.loop_depth += 1
            self._statement(statement.body)
            self.loop_depth -= 1
            return

        if isinstance(statement, ast.ForStmt):
            start_type = self._expression(statement.start)
            self._require_same_type(
                ast.ValueType.INT, start_type, statement.start, "for-loop range start"
            )
            end_type = self._expression(statement.end)
            self._require_same_type(
                ast.ValueType.INT, end_type, statement.end, "for-loop range end"
            )
            previous_scope = self.scope
            self.scope = Scope(previous_scope)
            self.scope.define(
                Symbol(
                    statement.variable,
                    ast.ValueType.INT,
                    False,
                    SymbolKind.CONSTANT,
                    statement.span,
                )
            )
            self.loop_depth += 1
            self._statement(statement.body)
            self.loop_depth -= 1
            self.scope = previous_scope
            return

        if isinstance(statement, (ast.BreakStmt, ast.ContinueStmt)):
            if self.loop_depth == 0:
                keyword = "break" if isinstance(statement, ast.BreakStmt) else "continue"
                raise SemanticError(
                    f"{keyword} is only valid inside a loop", statement.span.start
                )
            return

        if isinstance(statement, ast.ReturnStmt):
            function = self.current_function
            if function is None:
                raise SemanticError("return is only valid inside a function", statement.span.start)
            if function.return_type is None:
                raise SemanticError(
                    "'main' cannot return a value", statement.span.start
                )
            if statement.value is None:
                raise SemanticError(
                    f"return from {function.name!r} requires a value",
                    statement.span.start,
                )
            actual_type = self._expression(statement.value)
            self._require_same_type(
                function.return_type,
                actual_type,
                statement.value,
                f"return value from {function.name!r}",
            )
            return

        raise SemanticError(
            f"unsupported statement {type(statement).__name__}", statement.span.start
        )

    def _expression(self, expression: ast.Expr) -> ast.ValueType:
        if isinstance(expression, ast.LiteralExpr):
            if expression.value_type is ast.ValueType.INT and not (
                -(1 << 63) <= int(expression.value) <= (1 << 63) - 1
            ):
                raise TypeCheckError(
                    "integer literal is outside the signed 64-bit range",
                    expression.span.start,
                )
            expression.inferred_type = expression.value_type
            return expression.value_type

        if isinstance(expression, ast.NameExpr):
            symbol = self.scope.resolve(expression.name)
            if symbol is None:
                if expression.name in self.functions:
                    raise SemanticError(
                        f"function {expression.name!r} cannot be used as a value",
                        expression.span.start,
                    )
                raise SemanticError(
                    f"undefined variable {expression.name!r}", expression.span.start
                )
            expression.inferred_type = symbol.value_type
            return symbol.value_type

        if isinstance(expression, ast.UnaryExpr):
            operand_type = self._expression(expression.operand)
            if expression.operator == "!":
                self._require_same_type(
                    ast.ValueType.BOOL,
                    operand_type,
                    expression.operand,
                    "operand of '!'",
                )
                result_type = ast.ValueType.BOOL
            elif expression.operator == "-":
                if operand_type not in _NUMERIC_TYPES:
                    raise TypeCheckError(
                        "unary '-' requires an int or float",
                        expression.operand.span.start,
                    )
                result_type = operand_type
            else:
                raise TypeCheckError(
                    f"unsupported unary operator {expression.operator!r}",
                    expression.span.start,
                )
            expression.inferred_type = result_type
            return result_type

        if isinstance(expression, ast.BinaryExpr):
            left_type = self._expression(expression.left)
            right_type = self._expression(expression.right)
            result_type = self._binary_type(expression, left_type, right_type)
            expression.inferred_type = result_type
            return result_type

        if isinstance(expression, ast.CallExpr):
            return self._call(expression, statement_context=False)

        if isinstance(expression, ast.FormattedStringExpr):
            for part in expression.parts:
                if isinstance(part, ast.Expr):
                    self._expression(part)
            expression.inferred_type = ast.ValueType.STRING
            return ast.ValueType.STRING

        raise TypeCheckError(
            f"unsupported expression {type(expression).__name__}",
            expression.span.start,
        )

    def _binary_type(
        self,
        expression: ast.BinaryExpr,
        left_type: ast.ValueType,
        right_type: ast.ValueType,
    ) -> ast.ValueType:
        operator = expression.operator
        if operator in {"+", "-", "*", "/", "%"}:
            if left_type != right_type or left_type not in _NUMERIC_TYPES:
                raise TypeCheckError(
                    f"operator {operator!r} requires operands of the same numeric type",
                    expression.span.start,
                )
            if operator == "%" and left_type is not ast.ValueType.INT:
                raise TypeCheckError(
                    "operator '%' requires int operands", expression.span.start
                )
            return left_type

        if operator in {"&&", "||"}:
            self._require_same_type(
                ast.ValueType.BOOL, left_type, expression.left, "logical operand"
            )
            self._require_same_type(
                ast.ValueType.BOOL, right_type, expression.right, "logical operand"
            )
            return ast.ValueType.BOOL

        if operator in {"==", "!="}:
            if left_type is not right_type:
                raise TypeCheckError(
                    "equality operands must have the same type", expression.span.start
                )
            return ast.ValueType.BOOL

        if operator in {"<", "<=", ">", ">="}:
            if left_type is not right_type or left_type not in _NUMERIC_TYPES:
                raise TypeCheckError(
                    f"operator {operator!r} requires operands of the same numeric type",
                    expression.span.start,
                )
            return ast.ValueType.BOOL

        raise TypeCheckError(
            f"unsupported binary operator {operator!r}", expression.span.start
        )

    def _call(
        self, expression: ast.CallExpr, *, statement_context: bool
    ) -> ast.ValueType:
        if expression.callee == "print":
            if not statement_context:
                raise SemanticError(
                    "print(...) is only valid as a statement", expression.span.start
                )
            if len(expression.arguments) != 1:
                raise SemanticError(
                    "print() requires exactly one argument", expression.span.start
                )
            self._expression(expression.arguments[0])
            expression.inferred_type = ast.ValueType.STRING
            return ast.ValueType.STRING

        if expression.callee in {"int", "float"}:
            if len(expression.arguments) != 1:
                raise SemanticError(
                    f"{expression.callee}() requires exactly one argument",
                    expression.span.start,
                )
            argument_type = self._expression(expression.arguments[0])
            if argument_type not in _NUMERIC_TYPES:
                raise TypeCheckError(
                    f"{expression.callee}() requires an int or float argument",
                    expression.arguments[0].span.start,
                )
            result_type = (
                ast.ValueType.INT
                if expression.callee == "int"
                else ast.ValueType.FLOAT
            )
            expression.inferred_type = result_type
            return result_type

        signature = self.functions.get(expression.callee)
        if signature is None:
            raise SemanticError(
                f"undefined function {expression.callee!r}", expression.span.start
            )
        if expression.callee == "main":
            raise SemanticError("'main' cannot be called directly", expression.span.start)
        if len(expression.arguments) != len(signature.parameter_types):
            raise SemanticError(
                f"function {expression.callee!r} expects "
                f"{len(signature.parameter_types)} argument(s), got "
                f"{len(expression.arguments)}",
                expression.span.start,
            )
        for index, (argument, expected) in enumerate(
            zip(expression.arguments, signature.parameter_types, strict=True), start=1
        ):
            actual = self._expression(argument)
            self._require_same_type(
                expected, actual, argument, f"argument {index} to {expression.callee!r}"
            )
        if signature.return_type is None:
            raise SemanticError(
                f"function {expression.callee!r} has no return value",
                expression.span.start,
            )
        expression.inferred_type = signature.return_type
        return signature.return_type

    @staticmethod
    def _require_same_type(
        expected: ast.ValueType,
        actual: ast.ValueType,
        node: ast.Node,
        context: str,
    ) -> None:
        if expected is not actual:
            raise TypeCheckError(
                f"{context} has type {actual.value}; expected {expected.value}",
                node.span.start,
            )

    @classmethod
    def _block_returns(cls, block: ast.Block) -> bool:
        for statement in block.statements:
            if isinstance(statement, ast.ReturnStmt):
                return True
            if isinstance(statement, ast.Block) and cls._block_returns(statement):
                return True
            if isinstance(statement, ast.IfStmt):
                if (
                    statement.else_branch is not None
                    and cls._block_returns(statement.then_branch)
                    and cls._block_returns(statement.else_branch)
                ):
                    return True
        return False
