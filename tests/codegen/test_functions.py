from translang.backend.compiler import compile_source
from translang.common.source import SourceFile


def test_codegen_emits_forward_prototypes_and_safe_identifier_prefixes() -> None:
    output = compile_source(
        SourceFile(
            "functions.tl",
            "fn main() { let switch: int = sum(1, 2); print(switch); } "
            "fn sum(a: int, b: int) -> int { return a + b; }",
        )
    )

    assert "int64_t tl_fn_sum(int64_t tl_v_a, int64_t tl_v_b);" in output
    assert "int64_t tl_fn_sum" in output
    assert "tl_v_switch" in output
