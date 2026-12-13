from __future__ import annotations

from translang.common.source import SourceLocation


class CompilerError(Exception):
    category = "compiler"

    def __init__(self, message: str, location: SourceLocation | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.location = location


class LexicalError(CompilerError):
    category = "lexical"


class TransLangSyntaxError(CompilerError):
    category = "syntax"


class SemanticError(CompilerError):
    category = "semantic"


class TypeCheckError(SemanticError):
    category = "type"


class CodeGenerationError(CompilerError):
    category = "code generation"


class NativeCompilerError(CompilerError):
    category = "native compiler"
