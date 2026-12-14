import pytest

from translang.common.errors import SemanticError
from translang.common.source import SourceFile
from translang.frontend.lexer import Lexer
from translang.frontend.parser import Parser
from translang.frontend.semantic import SemanticAnalyzer


def analyze(text: str):
    source = SourceFile("scopes.tl", text)
    return SemanticAnalyzer().analyze(Parser(Lexer(source).tokenize(), source).parse())


def test_shadowing_is_allowed_in_nested_scope() -> None:
    analyze(
        "fn main() { let value: int = 1; "
        "{ let value: int = 2; print(value); } print(value); }"
    )


def test_duplicate_declaration_and_undefined_name_fail() -> None:
    with pytest.raises(SemanticError, match="already declared"):
        analyze("fn main() { let x: int = 1; let x: int = 2; }")
    with pytest.raises(SemanticError, match="undefined variable"):
        analyze("fn main() { print(missing); }")


def test_loop_control_requires_a_loop() -> None:
    with pytest.raises(SemanticError, match="only valid inside a loop"):
        analyze("fn main() { break; }")


def test_for_variable_is_immutable_and_scoped_to_loop() -> None:
    with pytest.raises(SemanticError, match="cannot assign to constant"):
        analyze("fn main() { for i in 0..3 { i = 2; } }")
    with pytest.raises(SemanticError, match="undefined variable"):
        analyze("fn main() { for i in 0..3 { } print(i); }")


def test_for_range_endpoints_must_be_integers() -> None:
    with pytest.raises(SemanticError, match="expected int"):
        analyze('fn main() { for i in 0.0..3 { print(i); } }')


def test_compound_assignment_cannot_modify_a_constant() -> None:
    with pytest.raises(SemanticError, match="cannot assign to constant"):
        analyze("fn main() { const value: int = 1; value += 2; }")
