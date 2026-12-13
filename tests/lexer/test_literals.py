import pytest

from translang.common.errors import LexicalError
from translang.common.source import SourceFile
from translang.frontend.lexer import Lexer
from translang.frontend.tokens import TokenKind


def test_numeric_and_escaped_string_literals() -> None:
    tokens = Lexer(
        SourceFile("literals.tl", r'42 3.5 1e2 "line\nnext"')
    ).tokenize()

    assert [token.kind for token in tokens[:-1]] == [
        TokenKind.INTEGER,
        TokenKind.FLOAT,
        TokenKind.FLOAT,
        TokenKind.STRING,
    ]
    assert [token.literal for token in tokens[:-1]] == [42, 3.5, 100.0, "line\nnext"]


@pytest.mark.parametrize(
    "text",
    ['"unterminated', '"bad\\q"', "1e", "1e9999", "@"],
)
def test_malformed_literals_and_characters_are_errors(text: str) -> None:
    with pytest.raises(LexicalError):
        Lexer(SourceFile("bad.tl", text)).tokenize()


def test_integer_literal_beyond_negative_int64_magnitude_is_rejected() -> None:
    with pytest.raises(LexicalError):
        Lexer(SourceFile("bad-int.tl", str(1 << 63 | 1))).tokenize()
