from __future__ import annotations

import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest


@pytest.fixture
def compile_and_run(tmp_path: Path) -> Callable[[str], subprocess.CompletedProcess[str]]:
    compiler = shutil.which("gcc") or shutil.which("clang")
    if compiler is None:
        pytest.skip("integration tests require GCC or Clang")

    def run(source_text: str) -> subprocess.CompletedProcess[str]:
        source = tmp_path / "case.tl"
        executable = tmp_path / "program"
        source.write_text(source_text, encoding="utf-8")
        compilation = subprocess.run(
            [
                sys.executable,
                "-m",
                "translang",
                str(source),
                "-o",
                str(executable),
                "--compiler",
                Path(compiler).name,
            ],
            text=True,
            capture_output=True,
            check=False,
        )
        assert compilation.returncode == 0, compilation.stderr
        assert executable.is_file()
        return subprocess.run(
            [str(executable)],
            text=True,
            capture_output=True,
            check=False,
        )

    return run
