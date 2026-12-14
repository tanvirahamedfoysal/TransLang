def test_while_and_continue_preserve_control_flow(compile_and_run) -> None:
    result = compile_and_run(
        "fn main() { let i: int = 0; while i < 5 { "
        "i = i + 1; if i == 3 { continue; } print(i); } }"
    )

    assert result.returncode == 0
    assert result.stdout == "1\n2\n4\n5\n"


def test_for_ranges_are_exclusive_and_inclusive(compile_and_run) -> None:
    result = compile_and_run(
        "fn main() { "
        "for i in 0..3 { print(i); } "
        "for j in 0..=3 { print(j); } "
        "for k in 3..3 { print(k); } "
        "for k in 4..=3 { print(k); } }"
    )

    assert result.returncode == 0
    assert result.stdout == "0\n1\n2\n0\n1\n2\n3\n"


def test_for_continue_and_inclusive_max_integer(compile_and_run) -> None:
    result = compile_and_run(
        "fn main() { "
        "for i in 0..5 { if i == 2 { continue; } print(i); } "
        "for i in 9223372036854775807..=9223372036854775807 { print(i); } }"
    )

    assert result.returncode == 0
    assert result.stdout == "0\n1\n3\n4\n9223372036854775807\n"
