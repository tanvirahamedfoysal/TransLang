# TransLang

**TransLang (TL)** is a statically typed, compiled programming language designed with a simple, readable syntax and a native compilation workflow.

TransLang has its own compiler frontend, implemented in Python. The frontend includes lexical analysis, syntax analysis, abstract syntax tree (AST) construction, semantic analysis, static type checking, and C code generation. Rather than implementing machine-code generation from scratch, TransLang uses an existing C compiler such as GCC or Clang as its native compilation backend.

The goal is to provide a complete programming-language experience in which developers write `.tl` source files, compile them using the `translang` command, and generate native executables.

The compiler itself runs on Python. The generated programs are compiled to native machine code and do not require Python at runtime, provided the generated C code and any linked runtime support do not depend on Python.

> **Project status:** The repository may contain the project skeleton, language documentation, and conformance fixtures before the compiler implementation is complete. The frontend, code generation, CLI, and test runner should be considered implemented only when their corresponding modules and tests exist.

```translang
fn main() {
    let x: int = 10;
    let y: int = 20;

    print(x + y);
}
```

Compile:

```bash
translang hello.tl
```

Execute:

```bash
./t.out
```

Expected output:

```text
30
```

---

## Table of Contents

- [Project Overview](#project-overview)
- [Project Goals](#project-goals)
- [Compiler Architecture](#compiler-architecture)
- [Compilation Workflow](#compilation-workflow)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Directory and File Responsibilities](#directory-and-file-responsibilities)
- [Language Specification](#language-specification)
- [Data Types](#data-types)
- [Numeric Conversions](#numeric-conversions)
- [Formatted Strings](#formatted-strings)
- [Variables and Constants](#variables-and-constants)
- [Operators](#operators)
- [Control Flow](#control-flow)
- [Functions](#functions)
- [Compiler CLI](#compiler-cli)
- [Installation and Setup](#installation-and-setup)
- [Ubuntu Setup Guide](docs/UBUNTU_SETUP.md)
- [macOS Setup Guide](docs/MACOS_SETUP.md)
- [Windows Setup Guide](docs/WINDOWS_SETUP.md)
- [TransLang Book (LaTeX)](book/README.md)
- [Building and Installing the Compiler](#building-and-installing-the-compiler)
- [Using TransLang](#using-translang)
- [Code Generation](#code-generation)
- [Error Handling](#error-handling)
- [Testing](#testing)
- [Development Guidelines](#development-guidelines)
- [Memory Management](#memory-management)
- [Security Considerations](#security-considerations)
- [Current Limitations](#current-limitations)
- [Future Roadmap](#future-roadmap)
- [Contributing](#contributing)
- [License](#license)

---

## Project Overview

| Property | Description |
|---|---|
| Project name | TransLang |
| Short name | TL |
| Source extension | `.tl` |
| Compiler implementation language | Python |
| Programming paradigm | Statically typed, procedural |
| Compiler architecture | Custom Python frontend + C code-generation backend |
| Generated target language | C |
| Native compiler backend | GCC / Clang |
| Default executable | `t.out` |
| Default entry point | `fn main()` |
| Primary objective | Native executable generation |

TransLang separates language implementation from machine-code generation.

The Python compiler is responsible for understanding, validating, and translating TransLang programs. GCC or Clang is responsible for compiling the generated C source into native machine code and linking the final executable.

This architecture allows the language frontend to be developed independently of architecture-specific machine-code generation. It also keeps the frontend portable and makes it possible to add another backend in the future.

**Important distinction:** TransLang is not a Python-to-C transpiler. Python is the implementation language of the compiler. The compiler reads TransLang source code, builds its own representation of the program, validates it, and generates C code.

## Project Goals

The primary goals of TransLang are:

1. Develop an independent programming language with its own syntax and grammar.
2. Implement a lexer that converts source code into tokens.
3. Implement a parser that constructs an Abstract Syntax Tree (AST).
4. Implement semantic analysis and static type checking.
5. Implement symbol tables and lexical scope management.
6. Generate valid and semantically equivalent C source code from TransLang programs.
7. Integrate GCC and Clang as external compilation backends.
8. Generate native executables through a simple command-line interface.
9. Provide meaningful compiler diagnostics with source locations.
10. Maintain a modular architecture that supports future language features and alternative backends.
11. Keep the language frontend independent of the selected native compiler.

TransLang owns the language frontend, language semantics, validation, and code-generation logic. GCC and Clang are external native compilation tools, not substitutes for the TransLang compiler.

---

## Compiler Architecture

TransLang follows a compiler architecture consisting of a Python frontend and a native compilation backend.

### 1. Source and frontend

The frontend is implemented in Python and is responsible for:

- Reading `.tl` source files.
- Tokenization and lexical analysis.
- Syntax analysis.
- AST construction.
- Symbol resolution.
- Lexical scope management.
- Semantic analysis.
- Static type checking.
- Source-aware diagnostics.

### 2. C code-generation backend

The initial TransLang backend is also implemented in Python. It translates a validated AST into C source code.

It is responsible for:

- Translating validated AST nodes into C constructs.
- Generating required C headers and declarations.
- Generating function prototypes and definitions.
- Mapping TransLang types to C types.
- Preserving TransLang evaluation and control-flow semantics.
- Writing generated C source to a temporary or requested file.

### 3. Native compiler integration

GCC or Clang is invoked as an external process. This stage is responsible for:

- Compiling generated C source.
- Performing native code generation and linking.
- Reporting native compiler errors.
- Producing the final executable.

### Architecture diagram

```text
                 TransLang Source
                     hello.tl
                         |
                         v
                +------------------+
                |   Source Reader  |
                |     (Python)     |
                +------------------+
                         |
                         v
                +------------------+
                |      Lexer       |
                |     (Python)     |
                +------------------+
                         |
                         v
                +------------------+
                |      Parser      |
                |  Recursive       |
                |  Descent         |
                +------------------+
                         |
                         v
                +------------------+
                |       AST        |
                | Python dataclasses|
                +------------------+
                         |
                         v
                +------------------+
                | Semantic Analyzer|
                | Type Checking    |
                | Scope Resolution |
                +------------------+
                         |
                         v
                +------------------+
                |  C Code Generator|
                |     (Python)     |
                +------------------+
                         |
                         v
                +----------------------+
                | Generated C Source   |
                | translang_generated.c|
                +----------------------+
                         |
                         v
                +-----------------------+
                |      GCC / Clang      |
                |   External Process    |
                | C Compilation + Link  |
                +-----------------------+
                         |
                         v
                +------------------+
                | Native Executable|
                |      t.out       |
                +------------------+
```

### Backend independence

The frontend should not depend on GCC or Clang. It should produce a validated, backend-independent representation (initially the AST, and potentially a dedicated intermediate representation later).

The first implementation can generate C directly from the validated AST. A dedicated TransLang IR is not required for the initial milestone. Introducing an IR later will make additional backends, such as LLVM, easier to implement.

---

## Compilation Workflow

When a user executes:

```bash
translang hello.tl
```

TransLang performs these operations:

1. Reads and validates the specified `.tl` source file.
2. Passes the source text to the lexer.
3. Converts source characters into tokens with line and column information.
4. Passes the tokens to the parser.
5. Constructs an Abstract Syntax Tree.
6. Registers function signatures so forward function references can be resolved.
7. Performs semantic analysis.
8. Validates variable declarations, types, scopes, assignments, and function calls.
9. Passes the validated AST to the C code generator.
10. Generates equivalent C source code.
11. Writes the generated C source to a temporary or explicitly requested intermediate file.
12. Invokes the selected GCC or Clang executable using a safe process API.
13. Waits for the native compiler to finish and checks its exit status.
14. Produces the requested native executable if compilation succeeds.

If any frontend stage fails, native compilation must not proceed.

The default output executable is `t.out` in the current working directory. A custom path can be selected with `-o`.

The compiler should not report success when the native compiler fails. A failed compilation should not accidentally replace an existing executable with an incomplete output.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.14+ | Compiler implementation |
| Python standard library | Core implementation without mandatory runtime dependencies |
| `dataclasses` | AST and structured compiler data |
| `enum` | Token kinds and compiler states |
| `argparse` | Command-line interface |
| `pathlib` | Filesystem paths |
| `subprocess` | Safe invocation of GCC or Clang |
| `io.StringIO` | Efficient construction of generated C source |
| `pytest` | Unit and integration testing |
| `uv` | Python project and environment management |
| GCC | Native C compilation backend |
| Clang | Alternative native C compilation backend |
| C11 | Initial generated C language standard |
| Git | Version control |

The compiler implementation language and the generated target language are separate concerns: the compiler is written in Python, while its initial backend emits C.

No third-party Python dependency should be required by the compiler at runtime for the initial implementation. Development tools such as `pytest`, Ruff, or a type checker may be added as development dependencies.

---

# Project Structure

The project uses a Python `src` layout. The package lives under `src/translang`, and the command-line entry point is installed through `pyproject.toml`.

The following is the proposed implementation structure. It is a target architecture, not a claim that every module already exists.

```text
translang/
│
├── src/
│   └── translang/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py
│       │
│       ├── frontend/
│       │   ├── __init__.py
│       │   ├── lexer.py
│       │   ├── tokens.py
│       │   ├── parser.py
│       │   ├── ast.py
│       │   ├── semantic.py
│       │   ├── symbol_table.py
│       │   └── scope.py
│       │
│       ├── backend/
│       │   ├── __init__.py
│       │   ├── codegen.py
│       │   ├── compiler.py
│       │   └── process.py
│       │
│       ├── common/
│       │   ├── __init__.py
│       │   ├── errors.py
│       │   ├── source.py
│       │   └── diagnostics.py
│       │
│       └── runtime/
│           └── runtime.c
│
├── tests/
│   ├── lexer/
│   │   ├── test_keywords.py
│   │   ├── test_identifiers.py
│   │   ├── test_literals.py
│   │   └── test_operators.py
│   │
│   ├── parser/
│   │   ├── test_expressions.py
│   │   ├── test_statements.py
│   │   └── test_functions.py
│   │
│   ├── semantic/
│   │   ├── test_types.py
│   │   ├── test_scopes.py
│   │   └── test_functions.py
│   │
│   ├── codegen/
│   │   ├── test_expressions.py
│   │   ├── test_statements.py
│   │   └── test_functions.py
│   │
│   └── integration/
│       ├── conftest.py
│       ├── test_basic.py
│       ├── test_variables.py
│       ├── test_conditions.py
│       ├── test_loops.py
│       └── test_functions.py
│
├── examples/
│   ├── hello.tl
│   ├── variables.tl
│   ├── operators.tl
│   ├── conditions.tl
│   ├── loops.tl
│   ├── functions.tl
│   └── formatted_strings.tl
│
├── docs/
│   ├── LANGUAGE_SPEC.md
│   ├── GRAMMAR.md
│   ├── ARCHITECTURE.md
│   ├── UBUNTU_SETUP.md
│   └── WINDOWS_SETUP.md
│
├── book/
│   ├── main.tex
│   ├── README.md
│   └── chapters/
│       ├── introduction.tex
│       ├── getting-started.tex
│       ├── types-and-data.tex
│       ├── expressions-and-control-flow.tex
│       ├── functions.tex
│       ├── compiler-workflow.tex
│       ├── implementation-and-limits.tex
│       └── reference.tex
│
├── build/
│   └── .gitkeep
│
├── pyproject.toml
├── uv.lock
├── .python-version
├── .gitignore
├── README.md
└── LICENSE
```

`runtime/runtime.c` is optional. It should exist only if a language feature genuinely requires reusable C support code. The compiler itself is Python; this directory is for optional generated-program runtime support, not for implementing the compiler.

`uv.lock` is generated and maintained by uv. `.python-version` records the selected development Python version. Neither should be manually maintained as source code.

## Directory and File Responsibilities

### `src/translang/`

Contains the complete Python implementation of the TransLang compiler.

#### `__init__.py`

Marks the compiler package and may expose package metadata such as the version. Keep imports lightweight to avoid circular imports or unnecessary initialization.

#### `__main__.py`

Supports module execution:

```bash
python -m translang hello.tl
```

It should delegate to the CLI entry point rather than implement compiler logic itself.

#### `cli.py`

Implements the command-line interface using `argparse`.

Responsibilities:

- Parse command-line arguments.
- Display help and version information.
- Validate input and output options.
- Select GCC or Clang.
- Configure compilation options.
- Invoke the compiler pipeline.
- Convert compiler failures into meaningful process exit codes.

The CLI should coordinate the pipeline, not contain lexer, parser, semantic-analysis, or code-generation implementation.

### `src/translang/frontend/`

Contains the complete TransLang frontend.

#### `tokens.py`

Defines token kinds and token data structures.

A token should contain at least:

- Token kind.
- Original lexeme or literal value.
- Source file or source identifier.
- Line number.
- Column number.
- Start and end offsets where useful.

Use an `Enum` for token kinds and a dataclass for token instances.

#### `lexer.py`

Responsible for lexical analysis:

- Read source characters.
- Identify keywords and identifiers.
- Recognize integer and floating-point literals.
- Recognize strings and escape sequences.
- Recognize boolean literals.
- Recognize operators and punctuation.
- Track line and column positions.
- Produce a token sequence.
- Detect invalid characters and malformed literals.

The lexer should not parse statements or generate C code.

#### `parser.py`

Responsible for syntax analysis:

- Consume tokens.
- Validate the language grammar.
- Parse expressions with correct precedence and associativity.
- Parse declarations and assignments.
- Parse blocks and control-flow statements.
- Parse function declarations and calls.
- Construct AST nodes.
- Report source-aware syntax errors.

Use recursive descent parsing with precedence-based expression parsing (for example, precedence climbing or a set of precedence functions).

#### `ast.py`

Defines the Abstract Syntax Tree.

Use Python dataclasses to represent expressions and statements. The initial AST should cover:

- Literal expressions.
- Identifier expressions.
- Unary expressions.
- Binary expressions.
- Function-call expressions.
- Variable and constant declarations.
- Assignment statements.
- Print statements.
- If/else statements.
- While loops.
- Exclusive and inclusive integer range-based for loops.
- Break and continue statements.
- Return statements.
- Blocks.
- Function declarations.
- The program/root node.

AST nodes should retain source locations so semantic and code-generation diagnostics can point back to the original `.tl` file.

#### `semantic.py`

Responsible for semantic analysis and type checking:

- Validate identifiers and declarations.
- Resolve variable and function references.
- Check expression types.
- Validate assignments.
- Enforce constant immutability.
- Validate function calls and arguments.
- Validate return statements and return types.
- Validate conditions.
- Validate integer range endpoints and for-loop bindings.
- Validate loop-control statements.
- Verify the required entry point.
- Detect invalid or unreachable constructs where the language specification requires it.

Semantic analysis should produce a validated representation or annotate the AST with resolved symbols and inferred expression types.

#### `symbol_table.py`

Maintains symbol information.

A symbol may contain:

- Identifier name.
- Type.
- Mutability.
- Initialization status.
- Symbol category (variable, constant, function, parameter).
- Scope association.
- Declaration source location.

The symbol table should support efficient lookup and clear duplicate-declaration diagnostics.

#### `scope.py`

Manages lexical scopes:

- Create and enter scopes.
- Exit scopes.
- Resolve identifiers through the current and parent scopes.
- Detect duplicate declarations in the same scope.
- Preserve shadowing rules as defined by the language specification.
- Associate declarations with their owning scope.

A stack of scope objects is sufficient for the initial implementation.

### `src/translang/backend/`

Contains C code generation and native compiler integration.

#### `codegen.py`

Translates the validated AST into C source code.

Responsibilities:

- Generate C headers.
- Map TransLang types to C types.
- Generate function prototypes.
- Generate function definitions.
- Generate variable declarations and assignments.
- Generate expressions with correct precedence.
- Generate conditions, while loops, and integer range loops.
- Generate return statements.
- Generate output operations.
- Generate formatted-string interpolation.
- Map TransLang identifiers to safe C identifiers.
- Escape C string literals.
- Preserve TransLang evaluation order and semantics.

Use a controlled output builder such as `io.StringIO`. Code generation must operate on validated AST nodes; do not translate source code through regular expressions or textual keyword replacement.

#### `compiler.py`

Orchestrates the full compilation process:

1. Read the source.
2. Run the lexer.
3. Run the parser.
4. Run semantic analysis.
5. Generate C.
6. Optionally save generated C.
7. Invoke the native compiler.
8. Validate the result and report success or failure.

Keep the orchestration explicit. Individual stages should remain independently testable.

#### `process.py`

Responsible for invoking external programs safely.

Use Python's `subprocess` module with an argument list:

```python
command = [
    "gcc",
    "-std=c11",
    "-O2",
    "generated.c",
    "-o",
    "t.out",
]

result = subprocess.run(
    command,
    text=True,
    capture_output=True,
    check=False,
)
```

Do not construct a shell command by concatenating source paths, output paths, or other user-controlled values. Avoid `shell=True`.

This module should handle:

- Finding the selected compiler executable.
- Starting the process.
- Capturing or forwarding diagnostics.
- Checking the exit code.
- Handling a missing compiler.
- Reporting process-launch failures.

### `src/translang/common/`

Contains shared infrastructure used by multiple compiler stages.

#### `source.py`

Contains source-file and source-location abstractions.

Responsibilities:

- Represent source files.
- Preserve source text.
- Map offsets to line and column positions.
- Provide source spans for tokens and AST nodes.

#### `errors.py`

Defines structured compiler exceptions and error categories, such as:

- Lexical errors.
- Syntax errors.
- Semantic errors.
- Type errors.
- Code-generation errors.
- Native compiler errors.

Avoid using generic exceptions for expected user-program errors.

#### `diagnostics.py`

Formats compiler diagnostics.

Responsibilities:

- Display file, line, and column.
- Distinguish errors and warnings.
- Show relevant source lines when practical.
- Format expected-versus-found type messages.
- Preserve useful native compiler output.

### `src/translang/runtime/`

Contains optional C runtime support for generated programs.

Initially, most simple TransLang constructs should map directly to C and may not require a runtime library. Add runtime functions only when language semantics cannot be implemented cleanly through direct C generation.

The generated executable must not depend on the Python compiler package or Python interpreter.

### `tests/`

Contains tests separated by compiler stage so failures can be isolated.

- `lexer/`: Token recognition, literals, operators, and source positions.
- `parser/`: Grammar, precedence, AST construction, and syntax errors.
- `semantic/`: Types, scopes, declarations, functions, and control-flow validation.
- `codegen/`: C output, type mapping, escaping, and semantic preservation.
- `integration/`: Complete compile-and-execute workflows.

Use `pytest` for the test suite. TransLang `.tl` fixtures and `.expected` output files can also be stored alongside tests when useful.

### `examples/`

Contains valid TransLang programs demonstrating supported language features. Examples should also serve as manual integration tests.

### `docs/`

Contains the authoritative language and implementation documentation:

- `LANGUAGE_SPEC.md`: Syntax and normative language behavior.
- `GRAMMAR.md`: EBNF grammar.
- `ARCHITECTURE.md`: Compiler architecture and internal design.
- `UBUNTU_SETUP.md`: Install and use the `translang` command on Ubuntu.
- `WINDOWS_SETUP.md`: Install and use the `translang` command on Windows.

### `book/`

Contains the LaTeX source for the TransLang programming-language book. Its
chapters introduce the language, explain its current syntax and semantics, and
document the compiler workflow. See `book/README.md` for build instructions.

### `build/`

Contains generated development artifacts, such as temporary C files or local build outputs, when they need to be retained. It should not contain source files or user programs committed as part of the project.

### `pyproject.toml`

Defines package metadata, Python requirements, dependencies, development tools, and the installed `translang` command.

A minimal packaging configuration can use setuptools:

```toml
[build-system]
requires = ["setuptools>=75"]
build-backend = "setuptools.build_meta"

[project]
name = "translang"
version = "0.1.0"
description = "The TransLang compiler"
requires-python = ">=3.14"
dependencies = []

[project.optional-dependencies]
dev = [
    "pytest",
]

[project.scripts]
translang = "translang.cli:main"

[tool.setuptools]
package-dir = {"" = "src"}

[tool.setuptools.packages.find]
where = ["src"]

[tool.pytest.ini_options]
testpaths = ["tests"]
```

The Python requirement should match the version actually tested by the project. The example above intentionally declares a minimum version; update it if the implementation uses features requiring a newer Python release.

### `.gitignore`

Should exclude at least:

- `.venv/`
- `__pycache__/`
- `.pytest_cache/`
- `.ruff_cache/`
- `*.py[cod]`
- `build/` outputs, except a tracked `.gitkeep` if desired
- generated C files and executables
- editor- and operating-system-specific temporary files

---

# Language Specification

The initial TransLang language specification focuses on a statically typed procedural language.

## 1. Program Structure

Every executable TransLang program must contain exactly one entry-point function:

```translang
fn main() {
    print("Hello, TransLang!");
}
```

The entry point is:

```translang
fn main()
```

The compiler generates the native C `main(void)` function.

The TransLang `main` function must not accept parameters or declare a return type in the initial language version. The compiler should reject a missing entry point, duplicate entry points, or an invalid `main` signature.

## 2. Data Types

The initial version supports four primitive types.

| TransLang type | C representation | Description |
|---|---|---|
| `int` | `int64_t` | Signed 64-bit integer |
| `float` | `double` | Double-precision floating-point number |
| `string` | `const char*` | Immutable string value |
| `bool` | `bool` | Boolean value |

Example:

```translang
fn main() {
    let age: int = 22;
    let height: float = 5.8;
    let name: string = "TransLang";
    let active: bool = true;

    print(age);
    print(height);
    print(name);
    print(active);
}
```

The C generator should include the headers needed by the generated program, such as:

```c
#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>
#include <inttypes.h>
```

## 3. Numeric Conversions

Numeric conversions are explicit; TransLang does not silently convert between `int` and `float`. Use the type-named conversion expressions:

```translang
fn main() {
    let count: int = 7;
    let widened: float = float(count);
    let truncated: int = int(3.9);

    print(widened);
    print(truncated);
}
```

Conversion rules:

- `float(integer)` converts an `int` to a `float`. Large integers may lose precision because `float` is a 64-bit floating-point value.
- `int(number)` accepts an `int` or `float`. Converting a `float` truncates toward zero (`int(-3.9)` is `-3`).
- A float-to-int conversion must produce a value representable by the signed 64-bit `int` type. A non-finite or out-of-range value reports a runtime conversion error.
- Other argument types, including `bool` and `string`, are rejected.
- Assignments, function arguments, returns, and mixed-type arithmetic do not insert implicit numeric conversions. Convert explicitly where needed, for example `float(count) + rate`.

The conversion behavior must be implemented consistently by the C backend. A direct C cast is not sufficient for float-to-int conversion unless the generated code first enforces TransLang's finite-value and range requirements.

## 4. Variables

Variables are declared using `let`.

Syntax:

```translang
let variable_name: type = expression;
```

Example:

```translang
fn main() {
    let age: int = 22;
    let score: float = 95.5;

    age = 23;

    print(age);
    print(score);
}
```

Rules:

- Type annotations are mandatory.
- Initialization is mandatory.
- Variables are mutable.
- Duplicate declarations in the same scope are invalid.
- Variables cannot be accessed outside their scope.
- A variable must be declared before it is used.

## 5. Constants

Constants are declared using `const`.

Syntax:

```translang
const constant_name: type = expression;
```

Example:

```translang
fn main() {
    const pi: float = 3.14159;
    const maximum: int = 100;

    print(pi);
    print(maximum);
}
```

Constants cannot be reassigned. The semantic analyzer must reject reassignment even if the generated C representation could technically be modified through another mechanism.

## 6. Operators

### Arithmetic operators

| Operator | Description |
|---|---|
| `+` | Addition |
| `-` | Subtraction |
| `*` | Multiplication |
| `/` | Division |
| `%` | Modulo |

### Comparison operators

| Operator | Description |
|---|---|
| `==` | Equal |
| `!=` | Not equal |
| `>` | Greater than |
| `<` | Less than |
| `>=` | Greater than or equal |
| `<=` | Less than or equal |

### Logical operators

| Operator | Description |
|---|---|
| `&&` | Logical AND |
| `||` | Logical OR |
| `!` | Logical NOT |

### Assignment operators

| Operator | Description |
|---|---|
| `=` | Assignment |
| `+=` | Add and assign |
| `-=` | Subtract and assign |
| `*=` | Multiply and assign |
| `/=` | Divide and assign |
| `%=` | Modulo and assign (integers only) |

Compound assignment is available for mutable numeric variables and requires
matching numeric types. It uses the same overflow and division-by-zero checks
as the corresponding arithmetic operator.

Example:

```translang
fn main() {
    let a: int = 10;
    let b: int = 20;

    let sum: int = a + b;
    let difference: int = b - a;
    let product: int = a * b;
    let quotient: int = b / a;

    let total: int = sum;
    total += difference;
    total *= 2;

    print(sum);
    print(difference);
    print(product);
    print(quotient);
    print(total);
}
```

Signed integer overflow, integer division or modulo by zero, `INT64_MIN / -1`, and integer negation of `INT64_MIN` are runtime errors. Integer division truncates toward zero, and modulo has the sign of the dividend. Float division by zero is also a runtime error; other floating-point arithmetic uses binary64 behavior.

## 7. Operator Precedence

Operators follow these precedence rules.

| Priority | Operators | Associativity |
|---|---|---|
| Highest | Function calls, grouping | Left to right |
| 2 | `!`, unary `-` | Right to left |
| 3 | `*`, `/`, `%` | Left to right |
| 4 | `+`, `-` | Left to right |
| 5 | `<`, `>`, `<=`, `>=` | Left to right |
| 6 | `==`, `!=` | Left to right |
| 7 | `&&` | Left to right |
| Lowest | `||` | Left to right |

Parentheses can explicitly control evaluation order.

## 8. Output

The initial output function is `print()`:

```translang
fn main() {
    print("Hello World");
    print(100);
    print(3.14);
    print(true);
}
```

Each call prints its value followed by a newline. The initial implementation accepts exactly one argument.

The C backend should use type-correct output formatting. For example:

- `int`: `printf` with `PRId64`.
- `float`: a documented floating-point format.
- `string`: `%s`.
- `bool`: print the text `true` or `false`, not `1` or `0`.

## 9. Formatted Strings

An `f` prefix enables interpolation inside a string literal:

```translang
fn main() {
    let name: string = "TransLang";
    let count: int = 3;

    print(f"{name} has {count} features.");
}
```

Each `{expression}` is evaluated once, from left to right, and replaced with that value's text. Interpolations accept expressions of type `int`, `float`, `bool`, or `string`; their text uses the same representation as `print`. Use `{{` and `}}` to include literal braces. An unmatched brace is a syntax error.

This initial feature is interpolation only. Python format specifications (such as `:.2f`) and conversion flags (such as `!r`) are not supported. The fact that the compiler is implemented in Python does not mean TransLang formatted strings inherit Python f-string semantics.

See `docs/GRAMMAR.md` for grammar and `docs/LANGUAGE_SPEC.md` for normative behavior.

## 10. Conditional Statements

### If

```translang
fn main() {
    let age: int = 22;

    if age >= 18 {
        print("Adult");
    }
}
```

### If-else

```translang
fn main() {
    let age: int = 16;

    if age >= 18 {
        print("Adult");
    } else {
        print("Minor");
    }
}
```

Conditions must evaluate to `bool`. TransLang should not treat arbitrary integers or pointers as boolean conditions.

## 11. Loops

TransLang supports condition-based `while` loops and Rust-style integer range
loops. `..` excludes the upper bound, while `..=` includes it; the loop
variable is immutable and scoped to the loop:

```translang
fn main() {
    for i in 0..5 {
        print(i);
    }

    for i in 5..=7 {
        print(i);
    }
}
```

Ranges iterate upward by one, and their integer bounds are evaluated once
before the loop starts.

Loop-control statements:

```translang
break;
continue;
```

These statements are valid only inside loops. The semantic analyzer must reject them elsewhere.

## 12. Functions

Functions are declared using `fn`.

Syntax:

```translang
fn function_name(parameter: type) -> return_type {
    // Function body
}
```

Example:

```translang
fn add(a: int, b: int) -> int {
    return a + b;
}

fn main() {
    let result: int = add(10, 20);
    print(result);
}
```

Functions support:

- Multiple parameters.
- Explicit parameter types.
- Explicit return types.
- Function calls.
- Return statements.
- Return type checking.
- Argument count validation.
- Argument type validation.
- Forward function references, provided function signatures are registered before function-body analysis.

Functions other than `main` must return a value of their declared type on every path. Functions without return values are not supported in the initial language version.

---

# Compiler CLI

The compiler executable is named `translang`. It is exposed by the Python package installation configuration.

## Basic compilation

```bash
translang hello.tl
```

Expected behavior:

- Read the specified source file.
- Run the TransLang frontend.
- Generate C source code internally.
- Invoke the selected native compiler.
- Produce `t.out` in the current working directory.

## Custom output

```bash
translang hello.tl -o hello
```

Produces an executable named `hello`.

Execute:

```bash
./hello
```

## Select GCC

```bash
translang hello.tl --compiler gcc
```

## Select Clang

```bash
translang hello.tl --compiler clang
```

## Generate C without native compilation

```bash
translang hello.tl --emit-c
```

This option generates C source code without producing a native executable. The implementation must define a consistent output filename policy. A useful design is to accept `-o generated.c` with `--emit-c`, and otherwise derive a `.c` filename from the input source.

## Version

```bash
translang --version
```

## Help

```bash
translang --help
```

Additional options may be introduced later:

- `--check`: run frontend validation without generating or compiling C.
- `--keep-c`: retain the intermediate C source after successful native compilation.
- `-O0`, `-O1`, `-O2`, `-O3`: select native compiler optimization level.
- `--verbose`: display compilation stages and the native compiler command.
- `--compiler`: select `gcc` or `clang`.

The exact option syntax and behavior must remain consistent across releases.

---

# Installation and Setup

## Prerequisites

The development environment requires:

- Python version supported by the project.
- `uv` (recommended) or another Python package installer.
- GCC or Clang.
- Git.

A C compiler is required to compile TransLang programs, but it is not required to implement or run the Python frontend-only stages.

### macOS

Install Apple's command-line developer tools:

```bash
xcode-select --install
```

Check Clang:

```bash
clang --version
```

On macOS, the `gcc` command may refer to Apple Clang. This is acceptable as a C compilation backend, but document the actual compiler selected.

For a complete macOS installation, PATH setup, upgrade, and troubleshooting guide,
see the [macOS setup guide](docs/MACOS_SETUP.md).

### Windows

For Windows installation instructions, including installing GCC through MSYS2
and adding `translang` to your user PATH, see the
[Windows setup guide](docs/WINDOWS_SETUP.md).

### Ubuntu

For full Ubuntu installation instructions, including installing `translang` as a
terminal command available from any directory, see the
[Ubuntu setup guide](docs/UBUNTU_SETUP.md).

Install the native compiler tools required to build TransLang programs:

```bash
sudo apt update
sudo apt install build-essential clang git
```

Check GCC:

```bash
gcc --version
```

Check Clang:

```bash
clang --version
```

## Install uv

Follow the official uv installation instructions for the operating system, then verify:

```bash
uv --version
```

## Clone the repository

```bash
git clone <REPOSITORY_URL>
cd translang
```

## Set up the Python environment

```bash
uv sync --extra dev
```

This creates or updates the project virtual environment and installs the declared development dependencies.

## Run during development

```bash
uv run python -m translang --version
```

The installed project command can also be run through:

```bash
uv run translang --version
```

---

# Building and Installing the Compiler

Unlike the previous C implementation design, the TransLang compiler itself does not need to be compiled with Make. Python executes the compiler package.

## Install the project in editable mode

For development:

```bash
uv pip install --editable .
```

Alternatively, use uv's project environment and run commands through `uv run`.

## Install as a user tool

Install the package from the repository root:

```bash
uv python install 3.14
uv tool install --python 3.14 .
```

This installs `translang` in an isolated environment for the current user. Check
`uv tool dir --bin` and add that directory to PATH if the shell cannot find
the command. See the [Ubuntu setup guide](docs/UBUNTU_SETUP.md) for a complete
walkthrough.

## Verify installation

```bash
translang --version
translang --help
```

## Development and test commands

```bash
uv run pytest
```

If Ruff is added as a development dependency:

```bash
uv run ruff check .
uv run ruff format --check .
```

A Makefile is optional. It may provide convenient aliases for Python tasks, but it is not responsible for compiling the TransLang compiler itself.

Example optional Makefile:

```makefile
.PHONY: install test lint format clean

install:
	uv sync --extra dev

test:
	uv run pytest

lint:
	uv run ruff check .

format:
	uv run ruff format .

clean:
	rm -rf .pytest_cache .ruff_cache build dist *.egg-info
```

---

# Code Generation

TransLang generates C source code from its validated AST. The initial generated code targets standard C11.

## Example 1: Basic program

TransLang:

```translang
fn main() {
    let x: int = 10;
    print(x);
}
```

Generated C:

```c
#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>
#include <inttypes.h>

int main(void) {
    int64_t x = 10;

    printf("%" PRId64 "\n", x);

    return 0;
}
```

## Example 2: Conditions

TransLang:

```translang
fn main() {
    let age: int = 22;

    if age >= 18 {
        print("Adult");
    } else {
        print("Minor");
    }
}
```

Generated C:

```c
#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>
#include <inttypes.h>

int main(void) {
    int64_t age = 22;

    if (age >= 18) {
        printf("%s\n", "Adult");
    } else {
        printf("%s\n", "Minor");
    }

    return 0;
}
```

## Example 3: Functions

TransLang:

```translang
fn add(a: int, b: int) -> int {
    return a + b;
}

fn main() {
    let result: int = add(10, 20);
    print(result);
}
```

Generated C:

```c
#include <stdio.h>
#include <stdint.h>
#include <stdbool.h>
#include <inttypes.h>

int64_t add(int64_t a, int64_t b);

int64_t add(int64_t a, int64_t b) {
    return a + b;
}

int main(void) {
    int64_t result = add(10, 20);

    printf("%" PRId64 "\n", result);

    return 0;
}
```

The code generator must preserve TransLang semantics, not merely generate C code that looks similar.

Important requirements:

- TransLang integer values use a defined 64-bit representation.
- Boolean expressions have consistent semantics.
- String literals are correctly escaped.
- Constants cannot be reassigned.
- Evaluation order is preserved.
- Numeric conversion behavior is enforced.
- Division-by-zero and overflow behavior are explicitly defined.
- Generated C identifiers cannot collide unexpectedly with C keywords, runtime symbols, or other TransLang identifiers.
- C compiler diagnostics should be mapped to generated C when possible and accompanied by the originating TransLang source location when available.

The code generator should generate C from structured AST nodes. It must never copy arbitrary source fragments into generated C.

---

# Error Handling

Compiler errors should identify the original TransLang source file, line, and column.

The compiler should distinguish errors by compilation stage.

## Lexical error

```text
hello.tl:2:10: error: invalid character
```

## Syntax error

```text
hello.tl:3:5: error: expected ';' after variable declaration
```

## Semantic error

```text
hello.tl:4:15: error: undefined variable 'total'
```

## Type error

```text
hello.tl:2:20: error: type mismatch

Expected: int
Found:    string
```

## Backend error

```text
error: native compilation failed
```

The compiler should preserve useful GCC/Clang diagnostics and identify whether the failure occurred in the TransLang frontend, C generation, process launch, or native compilation.

A failed compilation must not be reported as successful, and an existing output executable should not be accidentally replaced by a failed build. Use a temporary output path and replace the requested output only after native compilation succeeds.

---

# Testing

Testing is essential for compiler correctness. TransLang uses a layered testing strategy with `pytest`.

## 1. Lexer tests

Test:

- Keywords.
- Identifiers.
- Integer literals.
- Floating-point literals.
- Strings and escape sequences.
- Boolean literals.
- Operators.
- Punctuation.
- Invalid characters.
- Malformed literals.
- Line and column tracking.

## 2. Parser tests

Test:

- Variable declarations.
- Constant declarations.
- Arithmetic expressions.
- Operator precedence and associativity.
- Conditional statements.
- Loops.
- Function declarations.
- Function calls.
- Return statements.
- Formatted strings.
- Invalid syntax and useful diagnostics.

## 3. Semantic tests

Test:

- Type compatibility.
- Undefined variables and functions.
- Duplicate declarations.
- Scope resolution and shadowing rules.
- Constant reassignment.
- Function argument validation.
- Return type validation and missing return paths.
- Numeric conversion argument types and float-to-int range checks.
- Rejection of implicit `int`/`float` conversions.
- Formatted-string interpolation types and malformed braces.
- Invalid loop-control statements.
- Entry-point validation.

## 4. Code-generation tests

Test:

- Correct C headers.
- Correct type mapping.
- Correct expression generation.
- Operator precedence preservation.
- Correct function prototypes.
- Correct statement generation.
- String escaping.
- Identifier mapping and collision avoidance.
- Numeric conversion support.
- Correct boolean and formatted-string output.
- Preservation of evaluation order.

These tests should inspect generated C source. Where appropriate, compile generated C with GCC or Clang as an additional validation step.

## 5. Integration tests

An integration test should:

1. Create or select a `.tl` source file.
2. Invoke the TransLang CLI.
3. Check the compiler exit status.
4. Verify that the native executable exists after successful compilation.
5. Execute the generated native executable.
6. Capture stdout and stderr.
7. Compare output against expected results.

Example:

```bash
translang examples/hello.tl
./t.out
```

Expected output:

```text
Hello, TransLang!
```

The test suite should verify successful compilation, expected runtime behavior, frontend failures, missing native compilers, native compilation failures, and safe handling of existing output files.

Tests that require GCC or Clang should detect whether the relevant compiler is installed and report a clear skip or prerequisite failure.

---

# Development Guidelines

The following rules should be maintained throughout development.

### 1. Keep compiler stages independent

- The lexer should not parse statements or generate C.
- The parser should not perform backend compilation.
- The semantic analyzer should not execute programs.
- The code generator should not re-parse source text.
- The process layer should not understand TransLang syntax.

### 2. Use AST-based code generation

All code generation should operate on AST nodes that have passed semantic validation. Avoid regular-expression-based or keyword-replacement-based transpilation.

### 3. Preserve source locations

Every token and relevant AST node should retain source location information. This enables useful diagnostics throughout compilation.

### 4. Separate language semantics from C behavior

C is the backend, not the definition of TransLang. Where C behavior differs from intended TransLang behavior, the compiler must implement the TransLang rules.

### 5. Keep the backend replaceable

The frontend should not depend directly on GCC or Clang. The validated AST, or a future IR, should be usable by another backend.

### 6. Keep generated code inspectable

Provide a way to emit and retain generated C source for debugging and learning.

### 7. Use Python's strengths appropriately

- Use dataclasses for structured compiler data.
- Use enums for token kinds and fixed categories.
- Use type annotations for compiler interfaces.
- Use `pathlib` for paths.
- Use `StringIO` or a dedicated writer for code generation.
- Use `subprocess.run` with argument lists for native compiler invocation.
- Keep global mutable state out of compiler stages.
- Prefer explicit stage inputs and outputs so each stage can be tested independently.

### 8. Follow consistent naming conventions

Recommended conventions:

- `snake_case` for Python modules, functions, and variables.
- `PascalCase` for Python classes and AST node types.
- `UPPER_SNAKE_CASE` for constants.
- Descriptive names for compiler stages and diagnostics.

### 9. Keep dependencies minimal

The compiler's initial runtime should rely on the Python standard library. Add dependencies only when they solve a clear problem.

---

# Memory Management

The TransLang compiler is implemented in Python, so the compiler does not manually allocate and free every token, AST node, or symbol-table entry.

Python manages object memory automatically through its memory-management system, including reference counting in CPython and cyclic garbage collection.

The compiler still needs clear object-lifetime and ownership design.

Important practices:

1. Avoid unnecessary copies of large source strings and token collections.
2. Keep compilation state scoped to a single compilation request.
3. Avoid global mutable symbol tables or parser state.
4. Release references to large intermediate structures when they are no longer needed.
5. Use temporary files safely and clean them up on success or failure.
6. Avoid retaining generated C buffers after they have been written unless requested.
7. Ensure repeated compilations in the same process do not leak state between source files.
8. Consider an arena-like allocation strategy only if profiling later demonstrates a real need; it is not required for the initial Python implementation.

The generated native program has different memory-management concerns from the compiler. TransLang's initial C representation should avoid exposing manual memory management to users. If later language features introduce heap allocation, ownership, or reference semantics, define those rules at the language level and implement them in the generated C or runtime support.

---

# Security Considerations

The native compilation backend executes an external compiler. It must be implemented carefully.

Important considerations:

- Never construct shell commands by concatenating untrusted input.
- Use `subprocess` with separate arguments and avoid `shell=True`.
- Validate input and output paths.
- Handle temporary files safely.
- Avoid writing generated files to unexpected locations.
- Check external compiler exit codes.
- Avoid silently overwriting existing executable files.
- Prevent generated identifiers from creating unintended C code.
- Escape all generated string literals correctly.
- Do not treat user-provided source text as trusted C code.
- Do not pass arbitrary TransLang source fragments directly to the C compiler.
- Avoid leaking environment secrets into diagnostics or logs.
- Handle very large or malformed source files without unbounded resource consumption where practical.

The generated C source must be derived from validated AST structures, not copied directly from arbitrary TransLang source fragments.

---

# Current Limitations

The initial TransLang release focuses on a small procedural language.

The following features are outside the initial implementation scope:

- Classes and object-oriented programming.
- Generics.
- Arrays and collections.
- Structs and enums.
- Pointers and manual pointer manipulation.
- Modules and import systems.
- Exception handling.
- Garbage collection for generated programs.
- Concurrency and multithreading.
- Advanced standard library functionality.
- Direct LLVM IR generation.
- Cross-compilation as a guaranteed feature.

These features may be introduced in later versions after the core language and compilation pipeline are stable.

Formatted strings currently support interpolation only; Python-style format specifications and conversion flags are intentionally outside this feature's scope.

The initial compiler depends on GCC or Clang being installed on the host system. The Python compiler package alone cannot produce a native executable without an available native backend.

---

# Future Roadmap

TransLang is intended to evolve beyond a basic C code generator.

## Phase 1: Core Python Compiler

- [ ] Define and stabilize the language specification.
- [ ] Set up Python package and `pyproject.toml`.
- [ ] Implement source reading and source locations.
- [ ] Implement token definitions.
- [ ] Implement lexer.
- [ ] Implement AST dataclasses.
- [ ] Implement recursive descent parser.
- [ ] Implement symbol table.
- [ ] Implement scope management.
- [ ] Implement semantic analysis.
- [ ] Implement static type checking.
- [ ] Implement C code generation.
- [ ] Implement safe GCC integration.
- [ ] Implement safe Clang integration.
- [ ] Implement CLI.
- [ ] Generate native executables.
- [ ] Add unit and integration tests.
- [ ] Add source-aware diagnostics.

## Phase 2: Language Expansion

- [ ] Arrays.
- [ ] More string operations.
- [ ] Structs.
- [ ] Enums.
- [x] For loops.
- [ ] Additional operators.
- [ ] More return-related capabilities.
- [ ] Module and import system.
- [ ] Improved standard library.

## Phase 3: Advanced Compiler Features

- [ ] Dedicated TransLang Intermediate Representation (IR).
- [ ] Constant folding.
- [ ] Dead code elimination.
- [ ] Control-flow analysis.
- [ ] Better diagnostic messages.
- [ ] Debug information.
- [ ] Optimization passes.
- [ ] Cross-compilation support where the selected backend and target toolchain permit it.

## Phase 4: Alternative Backend

- [ ] LLVM integration.
- [ ] Direct LLVM IR generation.
- [ ] Backend abstraction.
- [ ] Multiple target architectures.
- [ ] Advanced optimization pipeline.
- [ ] Evaluate whether performance-critical compiler components should remain in Python or be rewritten in a compiled language.

## Phase 5: Developer Experience

- [ ] TransLang formatter.
- [ ] Language syntax highlighting.
- [ ] Editor integration.
- [ ] Language Server Protocol (LSP).
- [ ] Documentation website.
- [ ] Package management.
- [ ] Build system for multi-file projects.
- [ ] Improved compiler installation and distribution.

---

# Contributing

Contributions, suggestions, bug reports, and improvements are welcome.

When contributing:

1. Follow the existing project architecture.
2. Keep frontend, code generation, and native compiler integration responsibilities separate.
3. Add tests for new language features.
4. Update the language specification when syntax or semantics change.
5. Avoid introducing unnecessary dependencies.
6. Document compiler behavior and breaking changes.
7. Run the test suite before submitting changes.
8. Keep Python code formatted and linted according to the project's configured tools.
9. Test generated programs with the supported GCC and/or Clang backends.

For substantial language changes, discuss the proposed syntax and semantics before implementation.

---

# License

Choose and document an open-source license before distributing the project.

---

## Project Philosophy

TransLang aims to demonstrate how a programming language can be designed and implemented from the ground up while leveraging existing compiler infrastructure.

The language frontend, grammar, type system, semantic rules, and C code-generation logic belong to TransLang. Python is the implementation language used to build those components. GCC and Clang are external compilation backends that turn generated C into native executables.

**Write the language. Build the compiler. Generate native code.**

**TransLang — TL.**
