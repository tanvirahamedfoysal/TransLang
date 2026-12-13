import subprocess
from unittest.mock import patch

import pytest

from translang.backend.compiler import compile_file
from translang.backend.process import default_native_compiler
from translang.common.errors import (
    CompilerError,
    NativeCompilerError,
    SemanticError,
)


@patch("translang.backend.process.sys.platform", "darwin")
def test_macos_uses_clang_by_default() -> None:
    assert default_native_compiler() == "clang"


@patch("translang.backend.process.sys.platform", "linux")
def test_linux_uses_gcc_by_default() -> None:
    assert default_native_compiler() == "gcc"


def test_functions_support_forward_calls_and_argument_order(compile_and_run) -> None:
    result = compile_and_run(
        "fn main() { print(join(mark(1), mark(2))); } "
        "fn mark(value: int) -> int { print(value); return value; } "
        "fn join(left: int, right: int) -> int { return left * 10 + right; }"
    )

    assert result.returncode == 0
    assert result.stdout == "1\n2\n12\n"


def test_formatted_strings_and_both_numeric_conversions(compile_and_run) -> None:
    result = compile_and_run(
        'fn main() { let count: int = 7; let widened: float = float(count); '
        'let truncated: int = int(-3.9); '
        'print(f"count={count}, float={widened}, int={truncated}, {{ok}}"); }'
    )

    assert result.returncode == 0
    assert result.stdout == "count=7, float=7, int=-3, {ok}\n"


def test_float_to_int_out_of_range_is_a_runtime_error(compile_and_run) -> None:
    result = compile_and_run(
        "fn main() { let value: int = int(1e100); print(value); }"
    )

    assert result.returncode != 0
    assert "outside the int64 range" in result.stderr


def test_failed_frontend_does_not_replace_existing_output(tmp_path) -> None:
    source = tmp_path / "invalid.tl"
    output = tmp_path / "program"
    source.write_text("fn main() { let value: int = true; }", encoding="utf-8")
    output.write_text("keep this file", encoding="utf-8")

    with pytest.raises(SemanticError):
        compile_file(source, output_path=output)

    assert output.read_text(encoding="utf-8") == "keep this file"


def test_output_path_cannot_overwrite_source_file(tmp_path) -> None:
    source = tmp_path / "source.tl"
    original = 'fn main() { print("safe"); }'
    source.write_text(original, encoding="utf-8")

    with pytest.raises(CompilerError, match="must not overwrite"):
        compile_file(source, output_path=source)

    assert source.read_text(encoding="utf-8") == original


def test_failed_native_compilation_does_not_replace_existing_output(tmp_path) -> None:
    source = tmp_path / "valid.tl"
    output = tmp_path / "program"
    source.write_text('fn main() { print("ok"); }', encoding="utf-8")
    output.write_text("keep this file", encoding="utf-8")

    with pytest.raises(NativeCompilerError, match="not found"):
        compile_file(source, output_path=output, compiler="translang-no-such-compiler")

    assert output.read_text(encoding="utf-8") == "keep this file"


@patch("translang.backend.process.shutil.which", return_value="gcc")
@patch("translang.backend.process.subprocess.run")
def test_native_compiler_failure_preserves_existing_output(
    mock_run, _mock_which, tmp_path
) -> None:
    source = tmp_path / "valid.tl"
    output = tmp_path / "program"
    source.write_text('fn main() { print("ok"); }', encoding="utf-8")
    output.write_text("keep this file", encoding="utf-8")
    mock_run.return_value = subprocess.CompletedProcess(
        args=["gcc"], returncode=1, stdout="", stderr="synthetic C error"
    )

    with pytest.raises(NativeCompilerError, match="synthetic C error"):
        compile_file(source, output_path=output)

    assert output.read_text(encoding="utf-8") == "keep this file"


def test_missing_native_compiler_is_reported(tmp_path) -> None:
    source = tmp_path / "valid.tl"
    source.write_text('fn main() { print("ok"); }', encoding="utf-8")

    with pytest.raises(NativeCompilerError, match="not found"):
        compile_file(source, compiler="translang-no-such-compiler")
