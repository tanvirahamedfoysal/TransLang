def test_while_and_continue_preserve_control_flow(compile_and_run) -> None:
    result = compile_and_run(
        "fn main() { let i: int = 0; while i < 5 { "
        "i = i + 1; if i == 3 { continue; } print(i); } }"
    )

    assert result.returncode == 0
    assert result.stdout == "1\n2\n4\n5\n"
