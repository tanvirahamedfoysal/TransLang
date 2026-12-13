from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from translang import __version__
from translang.backend.compiler import compile_file
from translang.backend.process import default_native_compiler
from translang.common.diagnostics import format_diagnostic
from translang.common.errors import CompilerError


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="translang",
        description="Compile TransLang source files to native executables.",
    )
    parser.add_argument("source", nargs="?", type=Path, help="input .tl source file")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="output executable, or generated C file with --emit-c",
    )
    parser.add_argument(
        "--compiler",
        choices=("gcc", "clang"),
        default=default_native_compiler(),
        help="native C compiler to use (default: clang on macOS, gcc otherwise)",
    )
    parser.add_argument(
        "--emit-c",
        action="store_true",
        help="write generated C without compiling a native executable",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate the source without generating output",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"TransLang {__version__}",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _argument_parser()
    arguments = parser.parse_args(argv)
    if arguments.source is None:
        parser.error("a source file is required unless --help or --version is used")
    if arguments.emit_c and arguments.check:
        parser.error("--emit-c and --check cannot be used together")
    if arguments.check and arguments.output is not None:
        parser.error("--output cannot be used with --check")

    try:
        result = compile_file(
            arguments.source,
            output_path=arguments.output,
            compiler=arguments.compiler,
            emit_c=arguments.emit_c,
            check_only=arguments.check,
        )
    except CompilerError as error:
        print(format_diagnostic(error), file=sys.stderr)
        return 1

    if result.checked_only:
        print(f"{arguments.source}: source is valid")
    elif arguments.emit_c:
        print(f"generated C: {result.output_path}")
    else:
        print(f"compiled {arguments.source} -> {result.output_path}")
    return 0
