# Install TransLang on macOS

This guide installs the `translang` command for your macOS user. After
installation, run `translang` from Terminal in any directory. TransLang
requires Python 3.14 or newer and Apple Clang or another native C compiler.

The project uses Apple Clang as the default compiler on macOS. GCC or Clang
can still be selected explicitly with `--compiler`.

## One-command installation

Paste this block into a Terminal window. It installs the Xcode command-line
tools when needed, installs `uv` and Python 3.14, installs TransLang from
GitHub, adds uv's tool directory to your PATH, and verifies the command.

```bash
bash -c 'set -euo pipefail
if ! clang --version >/dev/null 2>&1; then
    xcode-select --install
    echo "Finish the Xcode Command Line Tools installer, then rerun this command."
    exit 0
fi
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv python install 3.14
uv tool install --python 3.14 git+https://github.com/tanvirahamedfoysal/TransLang.git
path_line="export PATH=\"\$HOME/.local/bin:\$PATH\""
for startup_file in "$HOME/.zprofile" "$HOME/.zshrc"; do
    touch "$startup_file"
    grep -qxF "$path_line" "$startup_file" || printf "%s\n" "$path_line" >> "$startup_file"
done
translang --version'
```

After installation, open a new Terminal window or run:

```bash
source ~/.zprofile
source ~/.zshrc
```

Then compile a program with `translang hello.tl` and run it with `./t.out`.

## 1. Install macOS prerequisites

Install Apple's command-line developer tools:

```bash
xcode-select --install
```

After the installer finishes, verify Apple Clang:

```bash
clang --version
```

You can also install GCC through Homebrew if you prefer it:

```bash
brew install gcc
gcc-14 --version
```

Use the exact GCC executable name available from Homebrew, for example:

```bash
translang hello.tl --compiler gcc
```

Homebrew GCC is normally installed as `gcc-14`, `gcc-15`, or a similar
versioned name, while this project's `gcc` compiler option looks for `gcc`
on PATH. Apple Clang is the recommended default on macOS.

## 2. Install uv

Install `uv` using the official installer:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Start a new Terminal or load uv in the current shell:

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

Install Python 3.14 and TransLang from the checked-out project:

```bash
uv python install 3.14
uv tool install --python 3.14 .
```

`uv tool install` creates an isolated environment and installs `translang` in
uv's tool binary directory.

## 5. Put `translang` on PATH

Check the tool executable directory:

```bash
uv tool dir --bin
```

The standard directory is `~/.local/bin`. If `translang` is not found, add it
to the startup file for your shell:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.zprofile
source ~/.zprofile
```

For a shell that starts from `~/.zshrc`, use that file instead.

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

Choose another executable name:

```bash
translang hello.tl -o hello
./hello
```

macOS uses Clang automatically by default. Select it explicitly with:

```bash
translang hello.tl --compiler clang
```

To validate without generating output:

```bash
translang hello.tl --check
```

To save generated C without native compilation:

```bash
translang hello.tl --emit-c
```

## Upgrade

For an installation from GitHub:

```bash
uv tool install --force --python 3.14 git+https://github.com/tanvirahamedfoysal/TransLang.git
translang --version
```

For an installation from a local checkout:

```bash
cd /path/to/TransLang
git pull
uv tool install --force --python 3.14 .
translang --version
```

## Uninstall

```bash
uv tool uninstall translang
```

## Troubleshooting

- **`translang: command not found`:** confirm `uv tool dir --bin` is on PATH,
  then open a new Terminal or source `~/.zprofile`.
- **Python version error:** run `uv python install 3.14`, then repeat the
  `uv tool install` command.
- **`clang: command not found`:** run `xcode-select --install` and complete
  the developer tools installer.
- **Native compilation error:** run `translang --compiler clang hello.tl`
  and read the reported C compiler diagnostics.
