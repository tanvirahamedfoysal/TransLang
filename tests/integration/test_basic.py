import subprocess
import sys
from pathlib import Path

import pytest


def test_basic_program_compiles_and_runs(compile_and_run) -> None:
    result = compile_and_run(
        'fn main() { let x: int = 10; let y: int = 20; print(x + y); }'
    )

    assert result.returncode == 0
    assert result.stdout == "30\n"


def test_readme_hello_example_compiles_and_runs(compile_and_run) -> None:
    repository = Path(__file__).resolve().parents[2]
    source = (repository / "examples" / "hello.tl").read_text(encoding="utf-8")
    result = compile_and_run(source)

    assert result.returncode == 0
    assert result.stdout == "Hello, TransLang!\n"


def test_module_cli_reports_version() -> None:
    result = subprocess.run(
        [sys.executable, "-m", "translang", "--version"],
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0
    assert result.stdout.startswith("TransLang ")


def test_signed_int64_minimum_is_supported(compile_and_run) -> None:
    result = compile_and_run(
        "fn main() { let minimum: int = -9223372036854775808; print(minimum); }"
    )

    assert result.returncode == 0
    assert result.stdout == "-9223372036854775808\n"


@pytest.mark.parametrize(
    ("source", "message"),
    [
        (
            "fn main() { let maximum: int = 9223372036854775807; "
            "print(maximum + 1); }",
            "signed integer overflow",
        ),
        (
            "fn main() { let maximum: int = 9223372036854775807; "
            "print(maximum * 2); }",
            "signed integer overflow",
        ),
        ("fn main() { let value: int = 1; print(value / 0); }", "division by zero"),
        (
            "fn main() { let minimum: int = -9223372036854775808; "
            "print(minimum / -1); }",
            "signed integer overflow",
        ),
        (
            "fn main() { let minimum: int = -9223372036854775808; "
            "print(-minimum); }",
            "signed integer overflow",
        ),
        (
            "fn main() { let value: float = 1.0; print(value / 0.0); }",
            "float division by zero",
        ),
    ],
)
def test_runtime_arithmetic_failures_are_reported(
    compile_and_run, source: str, message: str
) -> None:
    result = compile_and_run(source)

    assert result.returncode != 0
    assert message in result.stderr
