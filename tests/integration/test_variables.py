def test_variables_and_constants_run_with_type_specific_output(compile_and_run) -> None:
    result = compile_and_run(
        'fn main() { let score: float = 95.5; const active: bool = true; '
        'print(score); print(active); }'
    )

    assert result.returncode == 0
    assert result.stdout == "95.5\ntrue\n"
