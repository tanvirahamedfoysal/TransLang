from __future__ import annotations

import io

from translang.common.errors import CodeGenerationError
from translang.frontend import ast


_C_TYPES = {
    ast.ValueType.INT: "int64_t",
    ast.ValueType.FLOAT: "double",
    ast.ValueType.STRING: "const char *",
    ast.ValueType.BOOL: "bool",
}

_RUNTIME_DECLARATIONS = """\
typedef struct TlStringBuilder TlStringBuilder;
_Noreturn void tl_runtime_error(const char *message);
int64_t tl_i64_add(int64_t left, int64_t right);
int64_t tl_i64_sub(int64_t left, int64_t right);
int64_t tl_i64_mul(int64_t left, int64_t right);
int64_t tl_i64_div(int64_t left, int64_t right);
int64_t tl_i64_mod(int64_t left, int64_t right);
int64_t tl_i64_neg(int64_t value);
int64_t tl_float_to_i64(double value);
double tl_f64_div(double left, double right);
void tl_print_i64(int64_t value);
void tl_print_f64(double value);
void tl_print_string(const char *value);
void tl_print_bool(bool value);
TlStringBuilder *tl_string_builder_create(void);
void tl_string_builder_append_text(TlStringBuilder *builder, const char *text);
void tl_string_builder_append_i64(TlStringBuilder *builder, int64_t value);
void tl_string_builder_append_f64(TlStringBuilder *builder, double value);
void tl_string_builder_append_bool(TlStringBuilder *builder, bool value);
char *tl_string_builder_finish(TlStringBuilder *builder);
"""


class CodeGenerator:
    def __init__(self) -> None:
        self.output = io.StringIO()
        self.indent = 0
        self.temporary_number = 0

    def generate(self, program: ast.Program) -> str:
        self._line("#include <stdbool.h>")
        self._line("#include <inttypes.h>")
        self._line("#include <stdint.h>")
        self._line("#include <stdio.h>")
        self._line("#include <stdlib.h>")
        self._line("#include <string.h>")
        self._line()
        for line in _RUNTIME_DECLARATIONS.splitlines():
            self._line(line)
        self._line()

        for function in program.functions:
            if function.name != "main":
                self._line(self._function_signature(function) + ";")
        if any(function.name != "main" for function in program.functions):
            self._line()

        for index, function in enumerate(program.functions):
            if index:
                self._line()
            self._function(function)
        return self.output.getvalue()

    def _function_signature(self, function: ast.FunctionDecl) -> str:
        if function.name == "main":
            return "int main(void)"
        if function.return_type is None:
            raise CodeGenerationError(
                f"function {function.name!r} has no return type", function.span.start
            )
        return_type = _C_TYPES[function.return_type]
        parameters = ", ".join(
            f"{_C_TYPES[param.parameter_type]} {self._variable_name(param.name)}"
            for param in function.parameters
        )
        return (
            f"{return_type} {self._function_name(function.name)}"
            f"({parameters if parameters else 'void'})"
        )

    def _function(self, function: ast.FunctionDecl) -> None:
        self._line(self._function_signature(function) + " {")
        self.indent += 1
        for statement in function.body.statements:
            self._statement(statement)
        if function.name == "main":
            self._line("return 0;")
        self.indent -= 1
        self._line("}")

    def _statement(self, statement: ast.Statement) -> None:
        if isinstance(statement, ast.VariableDecl):
            initializer = self._expression(statement.initializer)
            c_type = _C_TYPES[statement.declared_type]
            if not statement.mutable:
                c_type = self._const_type(statement.declared_type)
            self._line(
                f"{c_type} {self._variable_name(statement.name)} = {initializer};"
            )
            return

        if isinstance(statement, ast.Assignment):
            variable = self._variable_name(statement.name)
            value = self._expression(statement.value)
            if statement.operator == "=":
                self._line(f"{variable} = {value};")
                return

            value_type = self._type_of(statement.value)
            right = self._temporary(value_type, value)
            operator = statement.operator[0]
            if value_type is ast.ValueType.INT:
                helper = {
                    "+": "tl_i64_add",
                    "-": "tl_i64_sub",
                    "*": "tl_i64_mul",
                    "/": "tl_i64_div",
                    "%": "tl_i64_mod",
                }[operator]
                result = f"{helper}({variable}, {right})"
            elif operator == "/":
                result = f"tl_f64_div({variable}, {right})"
            else:
                result = f"({variable} {operator} {right})"
            self._line(f"{variable} = {result};")
            return

        if isinstance(statement, ast.ExpressionStmt):
            expression = statement.expression
            if not isinstance(expression, ast.CallExpr) or expression.callee != "print":
                raise CodeGenerationError(
                    "only print(...) can be emitted as an expression statement",
                    statement.span.start,
                )
            self._print_call(expression)
            return

        if isinstance(statement, ast.IfStmt):
            condition = self._condition(statement.condition)
            self._line(f"if ({condition}) {{")
            self.indent += 1
            for child in statement.then_branch.statements:
                self._statement(child)
            self.indent -= 1
            if statement.else_branch is None:
                self._line("}")
            else:
                self._line("} else {")
                self.indent += 1
                for child in statement.else_branch.statements:
                    self._statement(child)
                self.indent -= 1
                self._line("}")
            return

        if isinstance(statement, ast.WhileStmt):
            self._line("while (true) {")
            self.indent += 1
            condition = self._condition(statement.condition)
            self._line(f"if (!({condition})) {{")
            self.indent += 1
            self._line("break;")
            self.indent -= 1
            self._line("}")
            for child in statement.body.statements:
                self._statement(child)
            self.indent -= 1
            self._line("}")
            return

        if isinstance(statement, ast.ForStmt):
            start = self._expression(statement.start)
            start_value = self._temporary(self._type_of(statement.start), start)
            end = self._expression(statement.end)
            end_value = self._temporary(self._type_of(statement.end), end)
            variable = self._variable_name(statement.variable)
            if statement.inclusive:
                done = self._temporary(ast.ValueType.BOOL, "false")
                condition = f"!{done} && {variable} <= {end_value}"
                increment = (
                    f"{done} = ({variable} == {end_value}), "
                    f"{variable} = {done} ? {variable} : "
                    f"tl_i64_add({variable}, INT64_C(1))"
                )
            else:
                condition = f"{variable} < {end_value}"
                increment = (
                    f"{variable} = tl_i64_add({variable}, INT64_C(1))"
                )
            self._line(
                f"for (int64_t {variable} = {start_value}; "
                f"{condition}; {increment}) {{"
            )
            self.indent += 1
            for child in statement.body.statements:
                self._statement(child)
            self.indent -= 1
            self._line("}")
            return

        if isinstance(statement, ast.Block):
            self._line("{")
            self.indent += 1
            for child in statement.statements:
                self._statement(child)
            self.indent -= 1
            self._line("}")
            return

        if isinstance(statement, ast.BreakStmt):
            self._line("break;")
            return

        if isinstance(statement, ast.ContinueStmt):
            self._line("continue;")
            return

        if isinstance(statement, ast.ReturnStmt):
            if statement.value is None:
                raise CodeGenerationError(
                    "return statement has no value", statement.span.start
                )
            value = self._expression(statement.value)
            self._line(f"return {value};")
            return

        raise CodeGenerationError(
            f"unsupported statement {type(statement).__name__}", statement.span.start
        )

    def _print_call(self, expression: ast.CallExpr) -> None:
        if len(expression.arguments) != 1:
            raise CodeGenerationError(
                "print() requires exactly one argument", expression.span.start
            )
        value = expression.arguments[0]
        result = self._expression(value)
        value_type = self._type_of(value)
        printer = {
            ast.ValueType.INT: "tl_print_i64",
            ast.ValueType.FLOAT: "tl_print_f64",
            ast.ValueType.STRING: "tl_print_string",
            ast.ValueType.BOOL: "tl_print_bool",
        }[value_type]
        self._line(f"{printer}({result});")

    def _condition(self, expression: ast.Expr) -> str:
        value = self._expression(expression)
        if (
            isinstance(expression, ast.BinaryExpr)
            and expression.operator in {"==", "!=", "<", "<=", ">", ">="}
            and value.startswith("(")
            and value.endswith(")")
        ):
            return value[1:-1]
        return value

    def _expression(self, expression: ast.Expr) -> str:
        if isinstance(expression, ast.LiteralExpr):
            return self._literal(expression)

        if isinstance(expression, ast.NameExpr):
            return self._variable_name(expression.name)

        if isinstance(expression, ast.UnaryExpr):
            operand = self._expression(expression.operand)
            if expression.operator == "!":
                return f"(!{operand})"
            if expression.operator == "-" and self._type_of(expression) is ast.ValueType.INT:
                return f"tl_i64_neg({operand})"
            return f"(-{operand})"

        if isinstance(expression, ast.BinaryExpr):
            return self._binary_expression(expression)

        if isinstance(expression, ast.CallExpr):
            return self._call_expression(expression)

        if isinstance(expression, ast.FormattedStringExpr):
            return self._formatted_string(expression)

        raise CodeGenerationError(
            f"unsupported expression {type(expression).__name__}",
            expression.span.start,
        )

    def _binary_expression(self, expression: ast.BinaryExpr) -> str:
        operator = expression.operator
        left_type = self._type_of(expression.left)
        if operator in {"&&", "||"}:
            left = self._expression(expression.left)
            left_value = self._temporary(ast.ValueType.BOOL, left)
            result = self._new_temp_name()
            self._line(f"bool {result};")
            condition = left_value if operator == "&&" else f"!{left_value}"
            self._line(f"if ({condition}) {{")
            self.indent += 1
            right = self._expression(expression.right)
            self._line(f"{result} = {right};")
            self.indent -= 1
            self._line("} else {")
            self.indent += 1
            self._line(f"{result} = {'false' if operator == '&&' else 'true'};")
            self.indent -= 1
            self._line("}")
            return result

        left = self._expression(expression.left)
        left_value = self._temporary(left_type, left)
        right = self._expression(expression.right)
        right_value = self._temporary(self._type_of(expression.right), right)

        if operator in {"+", "-", "*", "/", "%"}:
            if left_type is ast.ValueType.INT:
                helpers = {
                    "+": "tl_i64_add",
                    "-": "tl_i64_sub",
                    "*": "tl_i64_mul",
                    "/": "tl_i64_div",
                    "%": "tl_i64_mod",
                }
                return f"{helpers[operator]}({left_value}, {right_value})"
            if operator == "/":
                return f"tl_f64_div({left_value}, {right_value})"
            return f"({left_value} {operator} {right_value})"

        if operator in {"==", "!="} and left_type is ast.ValueType.STRING:
            comparison = f"(strcmp({left_value}, {right_value}) == 0)"
            return f"(!{comparison})" if operator == "!=" else comparison
        return f"({left_value} {operator} {right_value})"

    def _call_expression(self, expression: ast.CallExpr) -> str:
        if expression.callee == "print":
            raise CodeGenerationError(
                "print(...) is only valid as a statement", expression.span.start
            )

        if expression.callee in {"int", "float"}:
            if len(expression.arguments) != 1:
                raise CodeGenerationError(
                    f"{expression.callee}() requires one argument",
                    expression.span.start,
                )
            argument = expression.arguments[0]
            argument_value = self._expression(argument)
            argument_type = self._type_of(argument)
            temporary = self._temporary(argument_type, argument_value)
            if expression.callee == "int":
                if argument_type is ast.ValueType.FLOAT:
                    return f"tl_float_to_i64({temporary})"
                return temporary
            if argument_type is ast.ValueType.INT:
                return f"((double){temporary})"
            return temporary

        arguments: list[str] = []
        for argument in expression.arguments:
            argument_value = self._expression(argument)
            arguments.append(
                self._temporary(self._type_of(argument), argument_value)
            )
        return f"{self._function_name(expression.callee)}({', '.join(arguments)})"

    def _formatted_string(self, expression: ast.FormattedStringExpr) -> str:
        builder = self._new_temp_name()
        self._line(f"TlStringBuilder *{builder} = tl_string_builder_create();")
        for part in expression.parts:
            if isinstance(part, str):
                if part:
                    self._line(
                        f"tl_string_builder_append_text({builder}, {self._c_string(part)});"
                    )
                continue

            value = self._expression(part)
            value_type = self._type_of(part)
            temporary = self._temporary(value_type, value)
            append = {
                ast.ValueType.INT: "tl_string_builder_append_i64",
                ast.ValueType.FLOAT: "tl_string_builder_append_f64",
                ast.ValueType.STRING: "tl_string_builder_append_text",
                ast.ValueType.BOOL: "tl_string_builder_append_bool",
            }[value_type]
            self._line(f"{append}({builder}, {temporary});")
        result = self._new_temp_name()
        self._line(f"char *{result} = tl_string_builder_finish({builder});")
        return result

    def _literal(self, expression: ast.LiteralExpr) -> str:
        value = expression.value
        if expression.value_type is ast.ValueType.INT:
            if value == -(1 << 63):
                return "INT64_MIN"
            return f"INT64_C({value})"
        if expression.value_type is ast.ValueType.FLOAT:
            return repr(float(value))
        if expression.value_type is ast.ValueType.BOOL:
            return "true" if value else "false"
        if expression.value_type is ast.ValueType.STRING:
            return self._c_string(str(value))
        raise CodeGenerationError(
            f"unsupported literal type {expression.value_type}", expression.span.start
        )

    def _temporary(self, value_type: ast.ValueType, expression: str) -> str:
        name = self._new_temp_name()
        self._line(f"{_C_TYPES[value_type]} {name} = {expression};")
        return name

    def _new_temp_name(self) -> str:
        name = f"_tl_tmp_{self.temporary_number}"
        self.temporary_number += 1
        return name

    @staticmethod
    def _type_of(expression: ast.Expr) -> ast.ValueType:
        if expression.inferred_type is None:
            raise CodeGenerationError(
                "expression has not passed semantic analysis", expression.span.start
            )
        return expression.inferred_type

    @staticmethod
    def _function_name(name: str) -> str:
        return f"tl_fn_{name}"

    @staticmethod
    def _variable_name(name: str) -> str:
        return f"tl_v_{name}"

    @staticmethod
    def _const_type(value_type: ast.ValueType) -> str:
        if value_type is ast.ValueType.STRING:
            return "const char * const"
        return f"const {_C_TYPES[value_type]}"

    @staticmethod
    def _c_string(value: str) -> str:
        encoded = value.encode("utf-8")
        escaped: list[str] = ['"']
        for byte in encoded:
            if byte == 0x22:
                escaped.append(r"\"")
            elif byte == 0x5C:
                escaped.append(r"\\")
            elif byte == 0x0A:
                escaped.append(r"\n")
            elif byte == 0x0D:
                escaped.append(r"\r")
            elif byte == 0x09:
                escaped.append(r"\t")
            elif 0x20 <= byte <= 0x7E:
                escaped.append(chr(byte))
            else:
                escaped.append(f"\\{byte:03o}")
        escaped.append('"')
        return "".join(escaped)

    def _line(self, line: str = "") -> None:
        if line:
            self.output.write("    " * self.indent)
            self.output.write(line)
        self.output.write("\n")
