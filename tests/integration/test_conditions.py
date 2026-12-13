def test_if_else_selects_expected_branch(compile_and_run) -> None:
    result = compile_and_run(
        'fn main() { let age: int = 16; '
        'if age >= 18 { print("Adult"); } else { print("Minor"); } }'
    )

    assert result.returncode == 0
    assert result.stdout == "Minor\n"


def test_logical_and_short_circuits(compile_and_run) -> None:
    result = compile_and_run(
        "fn side_effect() -> bool { print(99); return true; } "
        "fn main() { if false && side_effect() { print(1); } print(2); }"
    )

    assert result.returncode == 0
    assert result.stdout == "2\n"
