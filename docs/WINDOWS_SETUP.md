# Install TransLang on Windows

This guide installs the `translang` command for your Windows user. Once
installed, run it from PowerShell in any directory. The compiler runs in an
isolated Python environment; generated programs are native executables and
do not need Python at runtime.

TransLang requires Python 3.14 or newer. `uv` installs and manages that
version. A native C compiler is also required to compile `.tl` programs. The
steps below use GCC from MSYS2's UCRT64 environment.

## One-command installation

On Windows 10/11 with `winget` available, paste this whole block into
PowerShell. It installs Git and MSYS2 if they are missing, installs GCC,
installs `uv` and Python 3.14, installs TransLang, and prints its version.
Windows may request permission to install Git or MSYS2. The default MSYS2
location is `C:\msys64`.

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $winget = Get-Command winget -ErrorAction SilentlyContinue
    if (-not $winget) {
        throw 'winget is required. Install App Installer from the Microsoft Store, then retry.'
    }

    $gitCommand = Get-Command git -ErrorAction SilentlyContinue
    if (-not $gitCommand) {
        winget install --id Git.Git --exact --silent --accept-package-agreements --accept-source-agreements
        if ($LASTEXITCODE -ne 0) { throw 'Git for Windows installation failed.' }
        $gitExe = Join-Path $env:ProgramFiles 'Git\cmd\git.exe'
    } else {
        $gitExe = $gitCommand.Source
    }
    if (-not (Test-Path $gitExe)) { throw "Git was not found at $gitExe." }
    $env:Path = "$(Split-Path $gitExe);$env:Path"

    $msysRoot = 'C:\msys64'
    $msysShell = Join-Path $msysRoot 'msys2_shell.cmd'
    if (-not (Test-Path $msysShell)) {
        winget install --id MSYS2.MSYS2 --exact --silent --accept-package-agreements --accept-source-agreements
        if ($LASTEXITCODE -ne 0) { throw 'MSYS2 installation failed.' }
    }
    if (-not (Test-Path $msysShell)) {
        throw "MSYS2 was not found at $msysRoot. Install MSYS2 to its default location and retry."
    }

    & $msysShell -defterm -no-start -ucrt64 -c 'pacman -Syu --noconfirm'
    if ($LASTEXITCODE -ne 0) { throw 'MSYS2 package update failed.' }
    & $msysShell -defterm -no-start -ucrt64 -c 'pacman -S --needed --noconfirm mingw-w64-ucrt-x86_64-gcc'
    if ($LASTEXITCODE -ne 0) { throw 'MSYS2 GCC installation failed.' }

    $gccBin = Join-Path $msysRoot 'ucrt64\bin'
    if (-not (Test-Path (Join-Path $gccBin 'gcc.exe'))) {
        throw "GCC was not found in $gccBin."
    }
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    if (($userPath -split ';') -notcontains $gccBin) {
        $updatedPath = if ([string]::IsNullOrWhiteSpace($userPath)) {
            $gccBin
        } else {
            "$userPath;$gccBin"
        }
        [Environment]::SetEnvironmentVariable('Path', $updatedPath, 'User')
    }
    $env:Path = "$gccBin;$env:Path"

    $uvCommand = Get-Command uv -ErrorAction SilentlyContinue
    if ($uvCommand) {
        $uvExe = $uvCommand.Source
    } else {
        powershell -ExecutionPolicy ByPass -Command "irm https://astral.sh/uv/install.ps1 | iex"
        if ($LASTEXITCODE -ne 0) { throw 'uv installation failed.' }
        $uvExe = Join-Path $env:USERPROFILE '.local\bin\uv.exe'
    }
    if (-not (Test-Path $uvExe)) { throw "uv was not found at $uvExe." }
    $env:Path = "$(Split-Path $uvExe);$env:Path"

    & $uvExe python install 3.14
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.14 installation failed.' }
    & $uvExe tool install --python 3.14 git+https://github.com/tanvirahamedfoysal/TransLang.git
    if ($LASTEXITCODE -ne 0) { throw 'TransLang installation failed.' }
    & $uvExe tool update-shell
    if ($LASTEXITCODE -ne 0) { throw 'Could not add the TransLang command to PATH.' }

    $toolBin = (& $uvExe tool dir --bin).Trim()
    $env:Path = "$toolBin;$env:Path"
    translang --version
}
```

After it finishes, open a new PowerShell window and use
`translang hello.tl -o hello.exe` to compile a program. This block assumes the
default MSYS2 installation directory; if you installed MSYS2 somewhere else,
follow the step-by-step instructions below instead.

## Before you start

Install [Git for Windows](https://git-scm.com/download/win), keeping the
installer option that makes Git available from the command line. Open
PowerShell and verify it is available:

```powershell
git --version
```

Git is needed because the installation command retrieves TransLang from
GitHub.

## 1. Install GCC with MSYS2

1. Download and install [MSYS2](https://www.msys2.org/).
2. Open **MSYS2 UCRT64** from the Start menu and update the package database:

   ```bash
   pacman -Syu
   ```

   If MSYS2 asks you to close the terminal, close it, reopen **MSYS2 UCRT64**,
   and run `pacman -Syu` again.
3. Install GCC:

   ```bash
   pacman -S --needed mingw-w64-ucrt-x86_64-gcc
   ```

The default MSYS2 installation path is `C:\msys64`. The GCC executable should
be at `C:\msys64\ucrt64\bin\gcc.exe`.

## 2. Add GCC to your user PATH

Open PowerShell and run the following. If MSYS2 is installed in a different
location, change `$gccBin` to that installation's `ucrt64\bin` directory.
This adds GCC to your Windows user PATH and makes it available in the current
PowerShell session:

```powershell
$gccBin = 'C:\msys64\ucrt64\bin'
if (-not (Test-Path (Join-Path $gccBin 'gcc.exe'))) {
    throw "GCC was not found in $gccBin. Install the MSYS2 UCRT64 GCC package first."
}

$userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
if (($userPath -split ';') -notcontains $gccBin) {
    $updatedPath = if ([string]::IsNullOrWhiteSpace($userPath)) {
        $gccBin
    } else {
        "$userPath;$gccBin"
    }
    [Environment]::SetEnvironmentVariable('Path', $updatedPath, 'User')
}
$env:Path = "$gccBin;$env:Path"
gcc --version
```

## 3. Install uv and TransLang

In PowerShell, install `uv` using its official installer:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Close and reopen PowerShell so the `uv` PATH change takes effect. Then install
Python 3.14 and TransLang:

```powershell
uv python install 3.14
uv tool install --python 3.14 git+https://github.com/tanvirahamedfoysal/TransLang.git
uv tool update-shell
```

`uv tool install` keeps TransLang isolated from other Python packages and
installs the `translang` command for your Windows user. It does not install a
system-wide package or modify system Python.

Close and reopen PowerShell once more, then verify both commands are available:

```powershell
Get-Command gcc
Get-Command translang
translang --version
translang --help
```

If `uv tool update-shell` reports that it cannot update PATH, find the tool
executable directory with:

```powershell
uv tool dir --bin
```

Add that directory to your Windows **User PATH** using **Edit environment
variables for your account**, then reopen PowerShell.

## 4. Compile a TransLang program

Create `hello.tl`:

```translang
fn main() {
    print("Hello, TransLang!");
}
```

Compile it to a Windows executable and run it:

```powershell
translang hello.tl -o hello.exe
.\hello.exe
```

You can invoke `translang` from a different directory by passing the source
file's path:

```powershell
translang C:\path\to\hello.tl -o C:\path\to\hello.exe
```

Select Clang instead of GCC with `--compiler clang` if Clang is installed and
available on PATH. Use `--check` to validate a source file without generating
output, or `--emit-c` to generate C without compiling a native executable.

## Upgrade

The installed command does not update automatically. After new code is pushed
to the repository's default branch, reinstall it from GitHub:

```powershell
uv tool install --force --python 3.14 git+https://github.com/tanvirahamedfoysal/TransLang.git
translang --version
```

## Uninstall

Remove TransLang and its isolated tool environment with:

```powershell
uv tool uninstall translang
```

GCC is installed separately by MSYS2 and can be removed or updated through
MSYS2's package manager.

## Troubleshooting

- **`translang` is not recognized:** run `uv tool dir --bin`, add the
  reported directory to your User PATH, and reopen PowerShell.
- **`gcc` is not recognized:** confirm `C:\msys64\ucrt64\bin` (or your MSYS2
  UCRT64 `bin` directory) is on PATH and that the GCC package is installed.
- **Native compilation fails:** check `gcc --version` and try
  `translang --compiler clang hello.tl` if Clang is installed.
