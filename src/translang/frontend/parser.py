from __future__ import annotations

from translang.common.errors import TransLangSyntaxError
from translang.common.source import SourceFile, SourceSpan
from translang.frontend import ast
from translang.frontend.lexer import Lexer, decode_string_text
from translang.frontend.tokens import Token, TokenKind


_PRECEDENCE = {
    TokenKind.OR_OR: 1,
    TokenKind.AND_AND: 2,
    TokenKind.EQUAL_EQUAL: 3,
    TokenKind.BANG_EQUAL: 3,
    TokenKind.LESS: 4,
    TokenKind.LESS_EQUAL: 4,
    TokenKind.GREATER: 4,
    TokenKind.GREATER_EQUAL: 4,
    TokenKind.PLUS: 5,
    TokenKind.MINUS: 5,
    TokenKind.STAR: 6,
    TokenKind.SLASH: 6,
    TokenKind.PERCENT: 6,
}

_TYPES = {value.value: value for value in ast.ValueType}


class Parser:
    def __init__(
        self,
        tokens: list[Token],
        source: SourceFile,
        *,
        allow_formatted_strings: bool = True,
    ) -> None:
        self.tokens = tokens
        self.source = source
        self.current = 0
        self.allow_formatted_strings = allow_formatted_strings

    def parse(self) -> ast.Program:
        functions: list[ast.FunctionDecl] = []
        start = self._peek().span.start.offset
        while not self._check(TokenKind.EOF):
            functions.append(self._function())
        end = self._peek().span.end.offset
        return ast.Program(self.source.span(start, end), functions)

    def _function(self) -> ast.FunctionDecl:
        start = self._expect(TokenKind.FN, "expected 'fn'").span.start.offset
        name = self._expect(TokenKind.IDENTIFIER, "expected function name")
        self._expect(TokenKind.LEFT_PAREN, "expected '(' after function name")
        parameters: list[ast.Parameter] = []

        if not self._check(TokenKind.RIGHT_PAREN):
            while True:
                parameter_start = self._peek().span.start.offset
                parameter_name = self._expect(
                    TokenKind.IDENTIFIER, "expected parameter name"
                )
                self._expect(TokenKind.COLON, "expected ':' after parameter name")
                parameter_type = self._type_name()
                parameters.append(
                    ast.Parameter(
                        parameter_name.lexeme,
                        parameter_type,
                        self.source.span(parameter_start, self._previous().span.end.offset),
                    )
                )
                if not self._match(TokenKind.COMMA):
                    break

        self._expect(TokenKind.RIGHT_PAREN, "expected ')' after parameters")
        return_type = None
        if self._match(TokenKind.ARROW):
            return_type = self._type_name()
        body = self._block()
        return ast.FunctionDecl(
            self.source.span(start, body.span.end.offset),
            name.lexeme,
            parameters,
            return_type,
            body,
        )

    def _type_name(self) -> ast.ValueType:
        token = self._expect(TokenKind.IDENTIFIER, "expected a type name")
        value_type = _TYPES.get(token.lexeme)
        if value_type is None:
            raise TransLangSyntaxError(
                f"unknown type {token.lexeme!r}", token.span.start
            )
        return value_type

    def _block(self) -> ast.Block:
        start = self._expect(TokenKind.LEFT_BRACE, "expected '{'").span.start.offset
        statements: list[ast.Statement] = []
        while not self._check(TokenKind.RIGHT_BRACE) and not self._check(
            TokenKind.EOF
        ):
            statements.append(self._statement())
        end = self._expect(TokenKind.RIGHT_BRACE, "expected '}' after block")
        return ast.Block(self.source.span(start, end.span.end.offset), statements)

    def _statement(self) -> ast.Statement:
        if self._match(TokenKind.LET, TokenKind.CONST):
            return self._variable_declaration(self._previous())
        if self._match(TokenKind.IF):
            return self._if_statement(self._previous())
        if self._match(TokenKind.WHILE):
            return self._while_statement(self._previous())
        if self._match(TokenKind.FOR):
            return self._for_statement(self._previous())
        if self._match(TokenKind.BREAK):
            token = self._previous()
            end = self._expect(TokenKind.SEMICOLON, "expected ';' after 'break'")
            return ast.BreakStmt(self.source.span(token.span.start.offset, end.span.end.offset))
        if self._match(TokenKind.CONTINUE):
            token = self._previous()
            end = self._expect(TokenKind.SEMICOLON, "expected ';' after 'continue'")
            return ast.ContinueStmt(
                self.source.span(token.span.start.offset, end.span.end.offset)
            )
        if self._match(TokenKind.RETURN):
            return self._return_statement(self._previous())
        if self._check(TokenKind.LEFT_BRACE):
            return self._block()
        if (
            self._check(TokenKind.IDENTIFIER)
            and self._peek_next().kind
            in {
                TokenKind.EQUAL,
                TokenKind.PLUS_EQUAL,
                TokenKind.MINUS_EQUAL,
                TokenKind.STAR_EQUAL,
                TokenKind.SLASH_EQUAL,
                TokenKind.PERCENT_EQUAL,
            }
        ):
            return self._assignment()
        return self._expression_statement()

    def _variable_declaration(self, keyword: Token) -> ast.VariableDecl:
        name = self._expect(TokenKind.IDENTIFIER, "expected variable name")
        self._expect(TokenKind.COLON, "expected ':' after variable name")
        declared_type = self._type_name()
        self._expect(TokenKind.EQUAL, "expected '=' before initializer")
        initializer = self._expression()
        end = self._expect(
            TokenKind.SEMICOLON, "expected ';' after variable declaration"
        )
        return ast.VariableDecl(
            self.source.span(keyword.span.start.offset, end.span.end.offset),
            name.lexeme,
            declared_type,
            initializer,
            keyword.kind is TokenKind.LET,
        )

    def _assignment(self) -> ast.Assignment:
        name = self._advance()
        operator = self._advance()
        value = self._expression()
        end = self._expect(TokenKind.SEMICOLON, "expected ';' after assignment")
        return ast.Assignment(
            self.source.span(name.span.start.offset, end.span.end.offset),
            name.lexeme,
            value,
            operator.lexeme,
        )

    def _if_statement(self, keyword: Token) -> ast.IfStmt:
        condition = self._expression()
        then_branch = self._block()
        else_branch = self._block() if self._match(TokenKind.ELSE) else None
        end = else_branch.span.end.offset if else_branch else then_branch.span.end.offset
        return ast.IfStmt(
            self.source.span(keyword.span.start.offset, end),
            condition,
            then_branch,
            else_branch,
        )

    def _while_statement(self, keyword: Token) -> ast.WhileStmt:
        condition = self._expression()
        body = self._block()
        return ast.WhileStmt(
            self.source.span(keyword.span.start.offset, body.span.end.offset),
            condition,
            body,
        )

    def _for_statement(self, keyword: Token) -> ast.ForStmt:
        variable = self._expect(TokenKind.IDENTIFIER, "expected loop variable")
        self._expect(TokenKind.IN, "expected 'in' after loop variable")
        start = self._expression()
        if self._match(TokenKind.RANGE, TokenKind.RANGE_INCLUSIVE):
            range_token = self._previous()
        else:
            raise TransLangSyntaxError(
                "expected '..' or '..=' after range start", self._peek().span.start
            )
        end = self._expression()
        body = self._block()
        return ast.ForStmt(
            self.source.span(keyword.span.start.offset, body.span.end.offset),
            variable.lexeme,
            start,
            end,
            range_token.kind is TokenKind.RANGE_INCLUSIVE,
            body,
        )

    def _return_statement(self, keyword: Token) -> ast.ReturnStmt:
        value = None if self._check(TokenKind.SEMICOLON) else self._expression()
        end = self._expect(TokenKind.SEMICOLON, "expected ';' after return")
        return ast.ReturnStmt(
            self.source.span(keyword.span.start.offset, end.span.end.offset), value
        )

    def _expression_statement(self) -> ast.ExpressionStmt:
        expression = self._expression()
        end = self._expect(TokenKind.SEMICOLON, "expected ';' after expression")
        return ast.ExpressionStmt(
            self.source.span(expression.span.start.offset, end.span.end.offset),
            expression,
        )

    def _expression(self, minimum_precedence: int = 1) -> ast.Expr:
        left = self._unary()
        while True:
            precedence = _PRECEDENCE.get(self._peek().kind, 0)
            if precedence < minimum_precedence:
                break
            operator = self._advance()
            right = self._expression(precedence + 1)
            left = ast.BinaryExpr(
                self.source.span(left.span.start.offset, right.span.end.offset),
                left,
                operator.lexeme,
                right,
            )
        return left

    def _unary(self) -> ast.Expr:
        if self._match(TokenKind.BANG, TokenKind.MINUS):
            operator = self._previous()
            if (
                operator.kind is TokenKind.MINUS
                and self._check(TokenKind.INTEGER)
                and self._peek().literal == 1 << 63
            ):
                value = self._advance()
                return ast.LiteralExpr(
                    self.source.span(operator.span.start.offset, value.span.end.offset),
                    -(1 << 63),
                    ast.ValueType.INT,
                )
            operand = self._unary()
            return ast.UnaryExpr(
                self.source.span(operator.span.start.offset, operand.span.end.offset),
                operator.lexeme,
                operand,
            )
        return self._primary()

    def _primary(self) -> ast.Expr:
        if self._match(TokenKind.TRUE, TokenKind.FALSE):
            token = self._previous()
            return ast.LiteralExpr(
                token.span,
                bool(token.literal),
                ast.ValueType.BOOL,
            )
        if self._match(TokenKind.INTEGER):
            token = self._previous()
            return ast.LiteralExpr(token.span, int(token.literal), ast.ValueType.INT)
        if self._match(TokenKind.FLOAT):
            token = self._previous()
            return ast.LiteralExpr(token.span, float(token.literal), ast.ValueType.FLOAT)
        if self._match(TokenKind.STRING):
            token = self._previous()
            return ast.LiteralExpr(token.span, str(token.literal), ast.ValueType.STRING)
        if self._match(TokenKind.FORMATTED_STRING):
            if not self.allow_formatted_strings:
                raise TransLangSyntaxError(
                    "nested formatted strings are not supported",
                    self._previous().span.start,
                )
            return self._formatted_string(self._previous())
        if self._match(TokenKind.IDENTIFIER):
            name = self._previous()
            if self._match(TokenKind.LEFT_PAREN):
                arguments: list[ast.Expr] = []
                if not self._check(TokenKind.RIGHT_PAREN):
                    while True:
                        arguments.append(self._expression())
                        if not self._match(TokenKind.COMMA):
                            break
                end = self._expect(TokenKind.RIGHT_PAREN, "expected ')' after arguments")
                return ast.CallExpr(
                    self.source.span(name.span.start.offset, end.span.end.offset),
                    name.lexeme,
                    arguments,
                )
            return ast.NameExpr(name.span, name.lexeme)
        if self._match(TokenKind.LEFT_PAREN):
            expression = self._expression()
            self._expect(TokenKind.RIGHT_PAREN, "expected ')' after expression")
            return expression

        token = self._peek()
        raise TransLangSyntaxError("expected an expression", token.span.start)

    def _formatted_string(self, token: Token) -> ast.FormattedStringExpr:
        raw = str(token.literal)
        body_start = token.span.start.offset + 2
        parts: list[str | ast.Expr] = []
        text: list[str] = []
        index = 0

        def flush_text() -> None:
            if text:
                parts.append("".join(text))
                text.clear()

        while index < len(raw):
            char = raw[index]
            absolute = body_start + index
            if char == "\\":
                decoded = decode_string_text(raw[index : index + 2], self.source, absolute)
                text.append(decoded)
                index += 2
                continue
            if raw.startswith("{{", index):
                text.append("{")
                index += 2
                continue
            if raw.startswith("}}", index):
                text.append("}")
                index += 2
                continue
            if char == "}":
                raise TransLangSyntaxError(
                    "unmatched '}' in formatted string",
                    self.source.location_at(absolute),
                )
            if char != "{":
                text.append(char)
                index += 1
                continue

            flush_text()
            closing = self._find_interpolation_end(raw, index + 1, body_start, token)
            expression_start = body_start + index + 1
            expression_end = body_start + closing
            parts.append(
                self._parse_expression_fragment(expression_start, expression_end)
            )
            index = closing + 1

        flush_text()
        return ast.FormattedStringExpr(token.span, parts)

    def _find_interpolation_end(
        self, raw: str, start: int, body_start: int, token: Token
    ) -> int:
        quote = False
        escaped = False
        for index in range(start, len(raw)):
            char = raw[index]
            if quote:
                if escaped:
                    escaped = False
                elif char == "\\":
                    escaped = True
                elif char == '"':
                    quote = False
                continue

            if char == '"' and index > 0 and raw[index - 1] == "f":
                raise TransLangSyntaxError(
                    "nested formatted strings are not supported",
                    self.source.location_at(body_start + index - 1),
                )
            if char == '"':
                quote = True
            elif char == "}":
                return index

        raise TransLangSyntaxError(
            "unmatched '{' in formatted string", token.span.start
        )

    def _parse_expression_fragment(self, start: int, end: int) -> ast.Expr:
        if start == end:
            raise TransLangSyntaxError(
                "formatted-string interpolation cannot be empty",
                self.source.location_at(start),
            )
        tokens = Lexer(self.source, start, end).tokenize()
        parser = Parser(
            tokens,
            self.source,
            allow_formatted_strings=False,
        )
        expression = parser._expression()
        if not parser._check(TokenKind.EOF):
            raise TransLangSyntaxError(
                "unexpected token in formatted-string interpolation",
                parser._peek().span.start,
            )
        return expression

    def _expect(self, kind: TokenKind, message: str) -> Token:
        if self._check(kind):
            return self._advance()
        raise TransLangSyntaxError(message, self._peek().span.start)

    def _match(self, *kinds: TokenKind) -> bool:
        if any(self._check(kind) for kind in kinds):
            self._advance()
            return True
        return False

    def _check(self, kind: TokenKind) -> bool:
        return self._peek().kind is kind

    def _advance(self) -> Token:
        if not self._check(TokenKind.EOF):
            self.current += 1
        return self._previous()

    def _peek(self) -> Token:
        return self.tokens[self.current]

    def _peek_next(self) -> Token:
        return self.tokens[min(self.current + 1, len(self.tokens) - 1)]

    def _previous(self) -> Token:
        return self.tokens[self.current - 1]
