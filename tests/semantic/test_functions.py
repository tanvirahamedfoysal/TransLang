import pytest

from translang.common.errors import SemanticError, TypeCheckError
from translang.common.source import SourceFile
from translang.frontend.lexer import Lexer
from translang.frontend.parser import Parser
from translang.frontend.semantic import SemanticAnalyzer


def analyze(text: str):
    source = SourceFile("functions.tl", text)
    return SemanticAnalyzer().analyze(Parser(Lexer(source).tokenize(), source).parse())


def test_forward_function_references_are_valid() -> None:
    analyze(
        "fn main() { print(double(4)); } "
        "fn double(value: int) -> int { return value * 2; }"
    )


def test_function_arguments_and_return_paths_are_checked() -> None:
    with pytest.raises(TypeCheckError, match="argument"):
        analyze("fn main() { print(add(true)); } fn add(x: int) -> int { return x; }")
    with pytest.raises(SemanticError, match="may finish without returning"):
        analyze("fn choose(flag: bool) -> int { if flag { return 1; } } fn main() {}")
