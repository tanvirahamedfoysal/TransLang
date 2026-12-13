# Install TransLang on Ubuntu

This guide installs the `translang` command for your Ubuntu user. After installation,
you can run `translang` from any directory, like other command-line tools. TransLang
is installed in an isolated Python environment; it does not replace Ubuntu's
Python or GCC.

The compiler package requires Python 3.14 or newer. `uv` installs a compatible
Python for TransLang if it is not already available. GCC is still needed to
turn TransLang programs into native executables.

## One-command installation

Paste this single command into an Ubuntu Bash terminal. It installs the
prerequisites, installs `uv` and Python 3.14, installs TransLang from GitHub,
adds uv's default tool directory to Bash PATH, and verifies the `translang` command.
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
translang --version'
```

After it completes, `translang` is available for your Ubuntu user. Start a new
terminal if you want to reload the PATH configuration. Then compile a program
with `translang hello.tl` and run the resulting executable with `./t.out`.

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

## 4. Install the `translang` command

Install Python 3.14 for the tool and install TransLang from the checked-out
project:

```bash
uv python install 3.14
uv tool install --python 3.14 .
```

`uv tool install` creates an isolated environment for TransLang and installs
the `translang` executable in uv's tool binary directory. No `sudo pip`, system
Python modification, or Make-based compiler build is needed. Once installed,
you can run `translang` from any working directory without activating a virtual
environment or returning to the cloned repository.

## 5. Put `translang` on PATH

Check uv's tool executable directory:

```bash
uv tool dir --bin
```

On a standard Ubuntu setup this is `~/.local/bin`. If `translang` is not found,
add that directory to PATH for future Bash sessions:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.profile"
source "$HOME/.profile"
```

If you use a different shell or configured a custom uv tool directory, add
the directory printed by `uv tool dir --bin` to that shell's startup file.

Verify the installation:

```bash
command -v translang
translang --version
translang --help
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
translang hello.tl
./t.out
```

The compiler writes `t.out` in the current directory. Choose another
executable name with `-o`:

```bash
translang hello.tl -o hello
./hello
```

Use Clang instead of GCC with `--compiler clang`. To validate a program
without generating output, use `translang hello.tl --check`. To save generated C
without compiling it, use `translang hello.tl --emit-c`.

## Upgrade

The installed command does not update automatically. After new code is pushed
to the repository's default branch, users who installed with the one-command
installer can fetch and install that version by running:

```bash
uv tool install --force --python 3.14 git+https://github.com/tanvirahamedfoysal/TransLang.git
translang --version
```

This reinstalls `translang` from the latest default-branch revision while keeping the
tool isolated from Ubuntu's system Python.

If you installed from a local checkout instead, pull the changes and reinstall
from that checkout:

```bash
cd /path/to/TransLang
git pull
uv tool install --force --python 3.14 .
translang --version
```

## Uninstall

Remove the command and its isolated tool environment with:

```bash
uv tool uninstall translang
```

This installs `translang` for the current Ubuntu user. To make it available to
another login account, install it for that account as well. A system package
managed by `apt` is not currently provided.

## Troubleshooting

- **`translang: command not found`:** confirm `uv tool dir --bin` is on PATH, then
  open a new terminal and run `command -v translang`.
- **Python version error:** run `uv python install 3.14`, then repeat the
  `uv tool install` command.
- **GCC not found:** install it with `sudo apt install build-essential`.
- **Native compilation error:** run `translang --compiler clang hello.tl` if Clang
  is installed, and read the reported C compiler diagnostics.
