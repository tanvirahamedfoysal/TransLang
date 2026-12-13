from translang.common.source import SourceFile
from translang.frontend.lexer import Lexer
from translang.frontend.tokens import TokenKind


def test_operators_and_punctuation_are_tokenized() -> None:
    source = SourceFile(
        "operators.tl",
        "+ - * / % = == ! != < <= > >= && || -> ( ) { } : ; ,",
    )
    kinds = [token.kind for token in Lexer(source).tokenize()]

    assert kinds == [
        TokenKind.PLUS,
        TokenKind.MINUS,
        TokenKind.STAR,
        TokenKind.SLASH,
        TokenKind.PERCENT,
        TokenKind.EQUAL,
        TokenKind.EQUAL_EQUAL,
        TokenKind.BANG,
        TokenKind.BANG_EQUAL,
        TokenKind.LESS,
        TokenKind.LESS_EQUAL,
        TokenKind.GREATER,
        TokenKind.GREATER_EQUAL,
        TokenKind.AND_AND,
        TokenKind.OR_OR,
        TokenKind.ARROW,
        TokenKind.LEFT_PAREN,
        TokenKind.RIGHT_PAREN,
        TokenKind.LEFT_BRACE,
        TokenKind.RIGHT_BRACE,
        TokenKind.COLON,
        TokenKind.SEMICOLON,
        TokenKind.COMMA,
        TokenKind.EOF,
    ]
