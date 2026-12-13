from translang.backend.compiler import compile_source
from translang.common.source import SourceFile


def test_codegen_preserves_short_circuit_and_loop_condition_evaluation() -> None:
    output = compile_source(
        SourceFile(
            "control.tl",
            "fn check() -> bool { return true; } "
            "fn main() { let i: int = 0; "
            "while i < 1 && check() { i = i + 1; } }",
        )
    )

    assert "if (_tl_tmp_" in output
    assert "while (true)" in output
