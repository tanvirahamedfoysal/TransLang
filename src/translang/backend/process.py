from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

from translang.common.errors import NativeCompilerError


def default_native_compiler() -> str:
    if sys.platform == "darwin":
        return "clang"
    return "gcc"


def run_native_compiler(
    compiler: str,
    generated_c: Path,
    runtime_c: Path,
    output: Path,
) -> None:
    executable = shutil.which(compiler)
    if executable is None:
        raise NativeCompilerError(
            f"native compiler {compiler!r} was not found on PATH"
        )

    command = [
        executable,
        "-std=c11",
        "-O2",
        str(generated_c),
        str(runtime_c),
        "-o",
        str(output),
    ]
    try:
        result = subprocess.run(
            command,
            text=True,
            capture_output=True,
            check=False,
        )
    except OSError as error:
        raise NativeCompilerError(
            f"could not start native compiler {compiler!r}: {error}"
        ) from error

    if result.returncode == 0:
        return

    diagnostics = "\n".join(
        part.strip() for part in (result.stdout, result.stderr) if part.strip()
    )
    detail = f"\n{diagnostics}" if diagnostics else ""
    raise NativeCompilerError(
        f"native compiler failed with exit code {result.returncode}{detail}"
    )
