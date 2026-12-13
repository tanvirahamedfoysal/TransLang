from translang.common.source import SourceFile
from translang.frontend import ast
from translang.frontend.lexer import Lexer
from translang.frontend.parser import Parser


def test_function_parameters_return_type_and_calls_parse() -> None:
    source = SourceFile(
        "functions.tl",
        "fn add(a: int, b: int) -> int { return a + b; } "
        "fn main() { let sum: int = add(1, 2); print(sum); }",
    )
    program = Parser(Lexer(source).tokenize(), source).parse()

    assert [function.name for function in program.functions] == ["add", "main"]
    assert program.functions[0].return_type is ast.ValueType.INT
    assert len(program.functions[0].parameters) == 2
    declaration = program.functions[1].body.statements[0]
    assert isinstance(declaration, ast.VariableDecl)
    assert isinstance(declaration.initializer, ast.CallExpr)
