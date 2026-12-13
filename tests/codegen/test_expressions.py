from translang.backend.compiler import compile_source
from translang.common.source import SourceFile


def generate(text: str) -> str:
    return compile_source(SourceFile("codegen.tl", text))


def test_integer_operations_use_checked_runtime_helpers() -> None:
    output = generate("fn main() { let x: int = 2 + 3 * 4; print(x); }")

    assert "tl_i64_add" in output
    assert "tl_i64_mul" in output
    assert "tl_print_i64" in output


def test_numeric_casts_and_fstrings_generate_runtime_calls() -> None:
    output = generate(
        'fn main() { let x: int = 7; let y: int = int(3.9); '
        'print(f"{float(x)} {y}"); }'
    )

    assert "tl_float_to_i64" in output
    assert "tl_string_builder_append_f64" in output
    assert "tl_string_builder_append_i64" in output
