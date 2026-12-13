from __future__ import annotations

from translang.common.errors import CompilerError


def format_diagnostic(error: CompilerError) -> str:
    location = error.location
    if location is None:
        return f"error: {error.message}"

    source = location.source
    lines = source.text.splitlines()
    source_line = lines[location.line - 1] if location.line <= len(lines) else ""
    prefix = (
        f"{source.name}:{location.line}:{location.column}: "
        f"{error.category} error: {error.message}"
    )
    if not source_line:
        return prefix

    caret = " " * (location.column - 1) + "^"
    return f"{prefix}\n{source_line}\n{caret}"
