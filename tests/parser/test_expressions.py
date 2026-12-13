import pytest

from translang.common.errors import TransLangSyntaxError
from translang.common.source import SourceFile
from translang.frontend import ast
from translang.frontend.lexer import Lexer
from translang.frontend.parser import Parser
from translang.frontend.tokens import TokenKind


def parse_expression(text: str) -> ast.Expr:
    source = SourceFile("expression.tl", text)
    parser = Parser(Lexer(source).tokenize(), source)
    expression = parser._expression()
    assert parser._peek().kind is TokenKind.EOF
    return expression


def test_operator_precedence_and_left_associativity() -> None:
    expression = parse_expression("1 + 2 * 3 - 4")

    assert isinstance(expression, ast.BinaryExpr)
    assert expression.operator == "-"
    assert isinstance(expression.left, ast.BinaryExpr)
    assert expression.left.operator == "+"
    assert isinstance(expression.left.right, ast.BinaryExpr)
    assert expression.left.right.operator == "*"


def test_formatted_string_contains_expression_nodes_and_escaped_braces() -> None:
    source = SourceFile("formatted.tl", 'f"{{{value + 1}}}"')
    parser = Parser(Lexer(source).tokenize(), source)
    expression = parser._expression()

    assert isinstance(expression, ast.FormattedStringExpr)
    assert expression.parts[0] == "{"
    assert isinstance(expression.parts[1], ast.BinaryExpr)
    assert expression.parts[2] == "}"


@pytest.mark.parametrize(
    "text",
    ['f"unmatched {"', 'f"unmatched }"', 'f"empty {}"'],
)
def test_invalid_expression_syntax_is_rejected(text: str) -> None:
    source = SourceFile("invalid.tl", text)
    with pytest.raises(TransLangSyntaxError):
        Parser(Lexer(source).tokenize(), source)._expression()
