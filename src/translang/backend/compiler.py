from __future__ import annotations

import os
import tempfile
from dataclasses import dataclass
from importlib import resources
from pathlib import Path

from translang.backend.codegen import CodeGenerator
from translang.backend.process import default_native_compiler, run_native_compiler
from translang.common.errors import CompilerError
from translang.common.source import SourceFile
from translang.frontend.lexer import Lexer
from translang.frontend.parser import Parser
from translang.frontend.semantic import SemanticAnalyzer


@dataclass(frozen=True, slots=True)
class CompilationResult:
    generated_c: str
    output_path: Path | None
    checked_only: bool


def compile_source(source: SourceFile) -> str:
    tokens = Lexer(source).tokenize()
    program = Parser(tokens, source).parse()
    SemanticAnalyzer().analyze(program)
    return CodeGenerator().generate(program)


def compile_file(
    input_path: Path,
    *,
    output_path: Path | None = None,
    compiler: str | None = None,
    emit_c: bool = False,
    check_only: bool = False,
) -> CompilationResult:
    if input_path.suffix != ".tl":
        raise CompilerError(
            f"TransLang source files must use the .tl extension: {str(input_path)!r}"
        )

    try:
        source = SourceFile.from_path(input_path)
    except (OSError, UnicodeError) as error:
        raise CompilerError(f"could not read source file {str(input_path)!r}: {error}") from error

    generated_c = compile_source(source)
    if check_only:
        return CompilationResult(generated_c, None, checked_only=True)

    if emit_c:
        destination = output_path or input_path.with_name(
            f"{input_path.stem}.generated.c"
        )
        _ensure_output_is_distinct_from_source(input_path, destination)
        _write_text_atomically(destination, generated_c)
        return CompilationResult(generated_c, destination, checked_only=False)

    destination = output_path or Path.cwd() / "t.out"
    _ensure_output_is_distinct_from_source(input_path, destination)
    if not destination.parent.exists():
        raise CompilerError(
            f"output directory does not exist: {str(destination.parent)!r}"
        )
    selected_compiler = compiler or default_native_compiler()

    temporary_path: Path | None = None
    try:
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{destination.name}.",
            suffix=".tmp",
            dir=destination.parent,
        )
        os.close(descriptor)
        temporary_path = Path(temporary_name)
        temporary_path.unlink()

        with tempfile.TemporaryDirectory(prefix="translang-") as temporary_directory:
            generated_path = Path(temporary_directory) / "translang_generated.c"
            generated_path.write_text(generated_c, encoding="utf-8")
            runtime_resource = resources.files("translang").joinpath(
                "runtime", "runtime.c"
            )
            with resources.as_file(runtime_resource) as runtime_path:
                run_native_compiler(
                    selected_compiler,
                    generated_path,
                    Path(runtime_path),
                    temporary_path,
                )
        os.replace(temporary_path, destination)
    except OSError as error:
        raise CompilerError(
            f"could not write executable {str(destination)!r}: {error}"
        ) from error
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)

    return CompilationResult(generated_c, destination, checked_only=False)


def _write_text_atomically(destination: Path, text: str) -> None:
    if not destination.parent.exists():
        raise CompilerError(
            f"output directory does not exist: {str(destination.parent)!r}"
        )
    temporary_path: Path | None = None
    try:
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{destination.name}.",
            suffix=".tmp",
            dir=destination.parent,
            text=True,
        )
        temporary_path = Path(temporary_name)
        with os.fdopen(descriptor, "w", encoding="utf-8") as output_file:
            output_file.write(text)
        os.replace(temporary_path, destination)
    except OSError as error:
        raise CompilerError(
            f"could not write generated C file {str(destination)!r}: {error}"
        ) from error
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def _ensure_output_is_distinct_from_source(input_path: Path, output_path: Path) -> None:
    if input_path.resolve() == output_path.resolve():
        raise CompilerError("output path must not overwrite the TransLang source file")
