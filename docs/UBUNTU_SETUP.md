# Install TransLang on Ubuntu

This guide installs the `tl` command for your Ubuntu user. After installation,
you can run `tl` from any directory, like other command-line tools. TransLang
is installed in an isolated Python environment; it does not replace Ubuntu's
Python or GCC.

The compiler package requires Python 3.14 or newer. `uv` installs a compatible
Python for TransLang if it is not already available. GCC is still needed to
turn TransLang programs into native executables.

## One-command installation

Paste this single command into an Ubuntu Bash terminal. It installs the
prerequisites, installs `uv` and Python 3.14, installs TransLang from GitHub,
adds uv's default tool directory to Bash PATH, and verifies the `tl` command.
It asks for `sudo` only to install Ubuntu packages.

```bash
bash -c 'set -euo pipefail
sudo apt-get update
sudo apt-get install -y build-essential ca-certificates curl git
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv python install 3.14
uv tool install --python 3.14 git+https://github.com/tanvirahamedfoysal/TransLang.git
path_line="export PATH=\"\$HOME/.local/bin:\$PATH\""
for startup_file in "$HOME/.profile" "$HOME/.bashrc"; do
    touch "$startup_file"
    grep -qxF "$path_line" "$startup_file" || printf "%s\n" "$path_line" >> "$startup_file"
done
tl --version'
```

After it completes, `tl` is available for your Ubuntu user. Start a new
terminal if you want to reload the PATH configuration. Then compile a program
with `tl hello.tl` and run the resulting executable with `./t.out`.

The command above installs from the repository's default Git branch. The
step-by-step instructions below explain each part and how to install from a
local checkout instead.

## 1. Install Ubuntu prerequisites

```bash
sudo apt update
sudo apt install -y build-essential ca-certificates curl git
```

Confirm GCC is available:

```bash
gcc --version
```

Clang is optional. To use it as an alternative backend:

```bash
sudo apt install -y clang
clang --version
```

## 2. Install uv

Install `uv` using its official installer:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Start a new terminal, or load uv into the current Bash session:

```bash
source "$HOME/.local/bin/env"
uv --version
```

## 3. Get the TransLang source

```bash
git clone https://github.com/tanvirahamedfoysal/TransLang.git
cd TransLang
```

## 4. Install the `tl` command

Install Python 3.14 for the tool and install TransLang from the checked-out
project:

```bash
uv python install 3.14
uv tool install --python 3.14 .
```

`uv tool install` creates an isolated environment for TransLang and installs
the `tl` executable in uv's tool binary directory. No `sudo pip`, system
Python modification, or Make-based compiler build is needed. Once installed,
you can run `tl` from any working directory without activating a virtual
environment or returning to the cloned repository.

## 5. Put `tl` on PATH

Check uv's tool executable directory:

```bash
uv tool dir --bin
```

On a standard Ubuntu setup this is `~/.local/bin`. If `tl` is not found,
add that directory to PATH for future Bash sessions:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.profile"
source "$HOME/.profile"
```

If you use a different shell or configured a custom uv tool directory, add
the directory printed by `uv tool dir --bin` to that shell's startup file.

Verify the installation:

```bash
command -v tl
tl --version
tl --help
```

## 6. Compile a TransLang program

Create `hello.tl`:

```translang
fn main() {
    print("Hello, TransLang!");
}
```

Compile and run it:

```bash
tl hello.tl
./t.out
```

The compiler writes `t.out` in the current directory. Choose another
executable name with `-o`:

```bash
tl hello.tl -o hello
./hello
```

Use Clang instead of GCC with `--compiler clang`. To validate a program
without generating output, use `tl hello.tl --check`. To save generated C
without compiling it, use `tl hello.tl --emit-c`.

## Upgrade or uninstall

When you pull new changes into the cloned repository, change to that
repository and reinstall the local checkout so the installed command uses
the updated source:

```bash
cd /path/to/TransLang
uv tool install --force --python 3.14 .
```

Remove the command and its isolated tool environment with:

```bash
uv tool uninstall translang
```

This installs `tl` for the current Ubuntu user. To make it available to
another login account, install it for that account as well. A system package
managed by `apt` is not currently provided.

## Troubleshooting

- **`tl: command not found`:** confirm `uv tool dir --bin` is on PATH, then
  open a new terminal and run `command -v tl`.
- **Python version error:** run `uv python install 3.14`, then repeat the
  `uv tool install` command.
- **GCC not found:** install it with `sudo apt install build-essential`.
- **Native compilation error:** run `tl --compiler clang hello.tl` if Clang
  is installed, and read the reported C compiler diagnostics.
