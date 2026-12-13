from translang.common.source import SourceFile
from translang.frontend.lexer import Lexer
from translang.frontend.tokens import TokenKind


def test_identifiers_allow_underscores_and_digits_after_first_character() -> None:
    tokens = Lexer(SourceFile("names.tl", "_value value_2 f formatted")).tokenize()

    assert [token.lexeme for token in tokens[:-1]] == [
        "_value",
        "value_2",
        "f",
        "formatted",
    ]
    assert all(token.kind is TokenKind.IDENTIFIER for token in tokens[:-1])


def test_f_prefix_is_only_special_when_followed_by_quote() -> None:
    tokens = Lexer(SourceFile("prefix.tl", 'f"hello {name}" f')).tokenize()

    assert tokens[0].kind is TokenKind.FORMATTED_STRING
    assert tokens[1].kind is TokenKind.IDENTIFIER


def test_tokens_keep_line_column_and_offset_locations() -> None:
    tokens = Lexer(SourceFile("locations.tl", "let\nvalue")).tokenize()

    assert tokens[1].location.line == 2
    assert tokens[1].location.column == 1
    assert tokens[1].location.offset == 4
