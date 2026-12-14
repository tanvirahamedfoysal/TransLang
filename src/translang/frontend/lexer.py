from __future__ import annotations

import math

from translang.common.errors import LexicalError
from translang.common.source import SourceFile
from translang.frontend.tokens import KEYWORDS, Token, TokenKind


_TWO_CHARACTER_TOKENS = {
    "->": TokenKind.ARROW,
    "..": TokenKind.RANGE,
    "+=": TokenKind.PLUS_EQUAL,
    "-=": TokenKind.MINUS_EQUAL,
    "*=": TokenKind.STAR_EQUAL,
    "/=": TokenKind.SLASH_EQUAL,
    "%=": TokenKind.PERCENT_EQUAL,
    "==": TokenKind.EQUAL_EQUAL,
    "!=": TokenKind.BANG_EQUAL,
    "<=": TokenKind.LESS_EQUAL,
    ">=": TokenKind.GREATER_EQUAL,
    "&&": TokenKind.AND_AND,
    "||": TokenKind.OR_OR,
}

_THREE_CHARACTER_TOKENS = {
    "..=": TokenKind.RANGE_INCLUSIVE,
}

_ONE_CHARACTER_TOKENS = {
    "+": TokenKind.PLUS,
    "-": TokenKind.MINUS,
    "*": TokenKind.STAR,
    "/": TokenKind.SLASH,
    "%": TokenKind.PERCENT,
    "=": TokenKind.EQUAL,
    "!": TokenKind.BANG,
    "<": TokenKind.LESS,
    ">": TokenKind.GREATER,
    "(": TokenKind.LEFT_PAREN,
    ")": TokenKind.RIGHT_PAREN,
    "{": TokenKind.LEFT_BRACE,
    "}": TokenKind.RIGHT_BRACE,
    ":": TokenKind.COLON,
    ";": TokenKind.SEMICOLON,
    ",": TokenKind.COMMA,
}

_STRING_ESCAPES = {
    '"': '"',
    "\\": "\\",
    "n": "\n",
    "r": "\r",
    "t": "\t",
}


def decode_string_text(raw: str, source: SourceFile, start: int) -> str:
    decoded: list[str] = []
    index = 0
    while index < len(raw):
        char = raw[index]
        if char != "\\":
            decoded.append(char)
            index += 1
            continue

        escape_offset = start + index
        index += 1
        if index >= len(raw):
            raise LexicalError(
                "incomplete escape sequence", source.location_at(escape_offset)
            )
        escaped = raw[index]
        if escaped not in _STRING_ESCAPES:
            raise LexicalError(
                f"unsupported escape sequence \\{escaped}",
                source.location_at(escape_offset),
            )
        decoded.append(_STRING_ESCAPES[escaped])
        index += 1
    return "".join(decoded)


class Lexer:
    def __init__(
        self, source: SourceFile, start: int = 0, end: int | None = None
    ) -> None:
        self.source = source
        self.text = source.text
        self.start = start
        self.current = start
        self.end = len(self.text) if end is None else min(end, len(self.text))
        if not 0 <= self.start <= self.end:
            raise ValueError("lexer range must be within the source")
        self.tokens: list[Token] = []

    def tokenize(self) -> list[Token]:
        while not self._at_end():
            self._skip_ignored()
            if self._at_end():
                break

            self.start = self.current
            self._scan_token()

        location = self.source.span(self.end, self.end)
        self.tokens.append(Token(TokenKind.EOF, "", None, location))
        return self.tokens

    def _scan_token(self) -> None:
        char = self._advance()

        if char.isascii() and (char.isalpha() or char == "_"):
            if char == "f" and self._peek() == '"':
                self._scan_string(formatted=True)
            else:
                self._identifier()
            return

        if char.isdigit() and char.isascii():
            self._number()
            return

        if char == '"':
            self._scan_string(formatted=False)
            return

        triple = char + self._peek() + self._peek_next()
        if triple in _THREE_CHARACTER_TOKENS:
            self._advance()
            self._advance()
            self._add(_THREE_CHARACTER_TOKENS[triple])
            return

        pair = char + self._peek()
        if pair in _TWO_CHARACTER_TOKENS:
            self._advance()
            self._add(_TWO_CHARACTER_TOKENS[pair])
            return

        if char in _ONE_CHARACTER_TOKENS:
            self._add(_ONE_CHARACTER_TOKENS[char])
            return

        if char in "&|":
            raise LexicalError(
                f"expected '{char}{char}'", self.source.location_at(self.start)
            )
        raise LexicalError(
            f"invalid character {char!r}", self.source.location_at(self.start)
        )

    def _skip_ignored(self) -> None:
        while not self._at_end():
            char = self._peek()
            if char in " \r\t\n":
                self._advance()
                continue
            if char == "/" and self._peek_next() == "/":
                while not self._at_end() and self._peek() != "\n":
                    self._advance()
                continue
            break

    def _identifier(self) -> None:
        while self._is_identifier_continue(self._peek()):
            self._advance()
        lexeme = self.text[self.start : self.current]
        kind = KEYWORDS.get(lexeme, TokenKind.IDENTIFIER)
        literal: object | None = None
        if kind is TokenKind.TRUE:
            literal = True
        elif kind is TokenKind.FALSE:
            literal = False
        self._add(kind, literal)

    def _number(self) -> None:
        while self._peek().isdigit() and self._peek().isascii():
            self._advance()

        is_float = False
        if self._peek() == "." and self._peek_next().isdigit():
            is_float = True
            self._advance()
            while self._peek().isdigit() and self._peek().isascii():
                self._advance()

        if self._peek() in "eE":
            is_float = True
            exponent_offset = self.current
            self._advance()
            if self._peek() in "+-":
                self._advance()
            if not (self._peek().isdigit() and self._peek().isascii()):
                raise LexicalError(
                    "malformed exponent in numeric literal",
                    self.source.location_at(exponent_offset),
                )
            while self._peek().isdigit() and self._peek().isascii():
                self._advance()

        lexeme = self.text[self.start : self.current]
        try:
            if is_float:
                value = float(lexeme)
                if not math.isfinite(value):
                    raise ValueError
                self._add(TokenKind.FLOAT, value)
                return

            value = int(lexeme, 10)
            if value > 1 << 63:
                raise ValueError
            self._add(TokenKind.INTEGER, value)
        except ValueError as error:
            raise LexicalError(
                "numeric literal is outside the supported range",
                self.source.location_at(self.start),
            ) from error

    def _scan_string(self, formatted: bool) -> None:
        if formatted:
            if self._peek() != '"':
                raise LexicalError(
                    "expected a quote after formatted-string prefix",
                    self.source.location_at(self.start),
                )
            self._advance()
        content_start = self.current

        while not self._at_end():
            char = self._peek()
            if char == '"':
                content_end = self.current
                self._advance()
                raw = self.text[content_start:content_end]
                if formatted:
                    self._add(TokenKind.FORMATTED_STRING, raw)
                else:
                    value = decode_string_text(raw, self.source, content_start)
                    self._add(TokenKind.STRING, value)
                return

            if char == "\n" or char == "\r":
                raise LexicalError(
                    "newline in string literal",
                    self.source.location_at(self.current),
                )
            if char == "\\":
                escape_start = self.current
                self._advance()
                if self._at_end():
                    raise LexicalError(
                        "unterminated string literal",
                        self.source.location_at(escape_start),
                    )
                self._advance()
                continue
            self._advance()

        raise LexicalError(
            "unterminated string literal", self.source.location_at(self.start)
        )

    def _add(self, kind: TokenKind, literal: object | None = None) -> None:
        self.tokens.append(
            Token(
                kind,
                self.text[self.start : self.current],
                literal,
                self.source.span(self.start, self.current),
            )
        )

    def _advance(self) -> str:
        char = self.text[self.current]
        self.current += 1
        return char

    def _peek(self) -> str:
        if self._at_end():
            return "\0"
        return self.text[self.current]

    def _peek_next(self) -> str:
        if self.current + 1 >= self.end:
            return "\0"
        return self.text[self.current + 1]

    def _at_end(self) -> bool:
        return self.current >= self.end

    @staticmethod
    def _is_identifier_continue(char: str) -> bool:
        return char.isascii() and (char.isalnum() or char == "_")
