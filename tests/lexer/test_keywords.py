from translang.common.source import SourceFile
from translang.frontend.lexer import Lexer
from translang.frontend.tokens import TokenKind


def test_language_keywords_are_tokenized() -> None:
    source = SourceFile(
        "keywords.tl",
        "fn let const if else while for in break continue return true false",
    )
    kinds = [token.kind for token in Lexer(source).tokenize()]

    assert kinds == [
        TokenKind.FN,
        TokenKind.LET,
        TokenKind.CONST,
        TokenKind.IF,
        TokenKind.ELSE,
        TokenKind.WHILE,
        TokenKind.FOR,
        TokenKind.IN,
        TokenKind.BREAK,
        TokenKind.CONTINUE,
        TokenKind.RETURN,
        TokenKind.TRUE,
        TokenKind.FALSE,
        TokenKind.EOF,
    ]
