import pytest

from translang.common.errors import SemanticError, TypeCheckError
from translang.common.source import SourceFile
from translang.frontend.lexer import Lexer
from translang.frontend.parser import Parser
from translang.frontend.semantic import SemanticAnalyzer


def analyze(text: str):
    source = SourceFile("semantic.tl", text)
    program = Parser(Lexer(source).tokenize(), source).parse()
    return SemanticAnalyzer().analyze(program)


def test_explicit_int_float_conversions_are_valid() -> None:
    program = analyze(
        "fn main() { let x: int = 4; let y: float = float(x); "
        "let z: int = int(3.9); print(f\"{y} {z}\"); }"
    )

    assert len(program.functions[0].body.statements) == 4


@pytest.mark.parametrize(
    "body",
    [
        'let x: int = 1; let y: float = x;',
        'let x: int = int(true);',
        'let x: float = float("1");',
        'let x: int = 1; let y: float = x + 1.0;',
    ],
)
def test_implicit_or_invalid_numeric_conversions_fail(body: str) -> None:
    with pytest.raises((SemanticError, TypeCheckError)):
        analyze(f"fn main() {{ {body} }}")


def test_main_is_required_and_has_a_fixed_signature() -> None:
    with pytest.raises(SemanticError, match="main"):
        analyze("fn helper() -> int { return 1; }")
    with pytest.raises(SemanticError, match="main"):
        analyze("fn main() -> int { return 0; }")


def test_compound_remainder_requires_integer_operands() -> None:
    with pytest.raises(TypeCheckError, match="requires int operands"):
        analyze("fn main() { let value: float = 4.0; value %= 2.0; }")
