def test_variables_and_constants_run_with_type_specific_output(compile_and_run) -> None:
    result = compile_and_run(
        'fn main() { let score: float = 95.5; const active: bool = true; '
        'print(score); print(active); }'
    )

    assert result.returncode == 0
    assert result.stdout == "95.5\ntrue\n"


def test_compound_assignments_apply_checked_arithmetic(compile_and_run) -> None:
    result = compile_and_run(
        "fn main() { "
        "let value: int = 20; "
        "value += 5; value -= 3; value *= 2; value /= 4; value %= 6; "
        "print(value); "
        "let ratio: float = 5.0; "
        "ratio += 1.0; ratio -= 2.0; ratio *= 3.0; ratio /= 2.0; "
        "print(ratio); }"
    )

    assert result.returncode == 0
    assert result.stdout == "5\n6\n"
