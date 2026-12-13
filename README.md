# TransLang

**TransLang (TL)** is a statically typed, compiled programming language designed with a simple, readable syntax and a native compilation workflow.

TransLang provides its own language frontend, including lexical analysis, syntax analysis, abstract syntax tree construction, semantic analysis, and C code generation. Instead of implementing machine-code generation from scratch, TransLang uses existing C compilers such as GCC and Clang as its compilation backend.

The ultimate goal is to provide a complete programming language experience in which developers can write `.tl` source files, compile them using the `tl` command, and generate native executables.

The repository currently contains the language documentation and conformance fixtures, but not a compiler implementation. The syntax and behavior below define the intended language; the `.tl` examples cannot yet be compiled here.

```
fn main() {
    let x: int = 10;
    let y: int = 20;

    print(x + y);
}
```

Compile:

```bash
tl hello.tl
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
- [Building the Compiler](#building-the-compiler)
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
| Implementation language | C |
| Programming paradigm | Statically typed, procedural |
| Compiler architecture | Custom frontend + C backend |
| Target language | C |
| Native compiler backend | GCC / Clang |
| Default executable | `t.out` |
| Default entry point | `fn main()` |
| Primary objective | Native executable generation |

TransLang is designed to separate language implementation from machine-code generation.

The compiler is responsible for understanding and validating TransLang programs. GCC or Clang handles the conversion of generated C code into native machine code and the final linking process.

This architecture makes it possible to develop a complete language without initially implementing an architecture-specific code generator.

## Project Goals

The primary goals of TransLang are:

1. Develop an independent programming language with its own syntax and grammar.
2. Implement a lexer that converts source code into tokens.
3. Implement a parser that constructs an Abstract Syntax Tree (AST).
4. Implement semantic analysis and static type checking.
5. Implement symbol tables and lexical scope management.
6. Generate valid and equivalent C source code from TransLang programs.
7. Integrate GCC and Clang as external compilation backends.
8. Generate native executables through a simple command-line interface.
9. Provide meaningful compiler diagnostics.
10. Maintain a modular architecture that supports future language features and alternative backends.

TransLang should own the language frontend and compilation logic. GCC and Clang should only be responsible for compiling the generated C code.

---

## Compiler Architecture

TransLang follows a compiler architecture consisting of two major parts.

### 1. Frontend

The frontend is entirely implemented as part of TransLang.

It is responsible for:

- Reading source files.
- Tokenization.
- Syntax analysis.
- AST construction.
- Symbol resolution.
- Scope management.
- Semantic analysis.
- Type checking.
- Compiler diagnostics.

### 2. Backend

The initial backend uses C as an intermediate compilation target.

It is responsible for:

- Translating the validated AST into C source code.
- Generating the required C headers and declarations.
- Writing generated C source files.
- Invoking GCC or Clang.
- Handling compilation and linking.
- Producing the final executable.

### Architecture Diagram

```text
                  TransLang Source
                      hello.tl
                         |
                         v
                +------------------+
                |   Source Reader  |
                +------------------+
                         |
                         v
                +------------------+
                |      Lexer       |
                | Lexical Analysis |
                +------------------+
                         |
                         v
                +------------------+
                |      Parser      |
                |  Syntax Analysis |
                +------------------+
                         |
                         v
                +------------------+
                |       AST        |
                |  Abstract Syntax |
                |       Tree       |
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
                | C Code Generator |
                +------------------+
                         |
                         v
              +----------------------+
              | Generated C Code     |
              | translang_generated.c|
              +----------------------+
                         |
                         v
              +-----------------------+
              |      GCC / Clang      |
              |                       |
              | C Compilation         |
              | Assembly Generation   |
              | Object Generation     |
              | Linking               |
              +-----------------------+
                         |
                         v
                +------------------+
                | Native Executable|
                |      t.out       |
                +------------------+
```

---

## Compilation Workflow

When a user executes:

```bash
tl hello.tl
```

TransLang performs the following operations:

1. Reads the specified `.tl` source file.
2. Passes the source code to the lexer.
3. Converts the source characters into tokens.
4. Passes the tokens to the parser.
5. Constructs an Abstract Syntax Tree.
6. Performs semantic analysis.
7. Validates variable declarations, types, scopes, and function calls.
8. Passes the validated AST to the C code generator.
9. Generates equivalent C source code.
10. Saves the generated C source to a temporary or intermediate file.
11. Invokes the selected GCC or Clang compiler.
12. Waits for the native compiler to finish.
13. Checks the compilation exit status.
14. Produces the requested executable.

If any frontend stage fails, native compilation must not proceed.

The default output executable is `t.out`.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| C | Compiler implementation |
| GCC | Native C compilation backend |
| Clang | Alternative native C compilation backend |
| Make | Build automation |
| POSIX process APIs | External compiler execution on supported Unix-like systems |
| Git | Version control |
| C11 | Initial generated C language standard |

The compiler implementation and the generated C code are separate concerns. The implementation language is C, and the generated code targets the C language.

---

# Project Structure

The project follows a modular architecture. Each component has a specific responsibility to keep the compiler maintainable and extensible.

```text
translang/
│
├── src/
│   │
│   ├── main.c
│   │
│   ├── cli/
│   │   ├── cli.c
│   │   └── args.c
│   │
│   ├── frontend/
│   │   ├── lexer.c
│   │   ├── parser.c
│   │   ├── ast.c
│   │   ├── semantic.c
│   │   ├── symbol_table.c
│   │   └── scope.c
│   │
│   ├── backend/
│   │   ├── codegen.c
│   │   ├── compiler.c
│   │   └── process.c
│   │
│   ├── common/
│   │   ├── token.c
│   │   ├── error.c
│   │   ├── memory.c
│   │   └── file.c
│   │
│   └── runtime/
│       └── runtime.c
│
├── include/
│   ├── cli.h
│   ├── args.h
│   ├── lexer.h
│   ├── parser.h
│   ├── ast.h
│   ├── semantic.h
│   ├── symbol_table.h
│   ├── scope.h
│   ├── codegen.h
│   ├── compiler.h
│   ├── process.h
│   ├── token.h
│   ├── error.h
│   ├── memory.h
│   └── file.h
│
├── tests/
│   │
│   ├── lexer/
│   │   ├── test_keywords.c
│   │   ├── test_identifiers.c
│   │   ├── test_literals.c
│   │   └── test_operators.c
│   │
│   ├── parser/
│   │   ├── test_expressions.c
│   │   ├── test_statements.c
│   │   └── test_functions.c
│   │
│   ├── semantic/
│   │   ├── test_types.c
│   │   ├── test_scopes.c
│   │   └── test_functions.c
│   │
│   ├── codegen/
│   │   ├── test_expressions.c
│   │   ├── test_statements.c
│   │   └── test_functions.c
│   │
│   ├── integration/
│   │   ├── test_basic.tl
│   │   ├── test_variables.tl
│   │   ├── test_conditions.tl
│   │   ├── test_loops.tl
│   │   └── test_functions.tl
│   └── spec/
│       ├── formatted_strings.tl
│       ├── formatted_strings.expected
│       ├── numeric_conversions.tl
│       └── numeric_conversions.expected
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
│   └── ARCHITECTURE.md
│
├── build/
│
├── .gitignore
├── Makefile
├── README.md
└── LICENSE
```

## Directory and File Responsibilities

### `src/`

Contains the complete implementation of the TransLang compiler.

#### `src/main.c`

The compiler entry point.

Responsibilities:

- Initialize the compiler.
- Receive command-line arguments.
- Initialize required components.
- Start the compilation process.
- Handle top-level errors.
- Release allocated resources.
- Return the appropriate process exit code.

The main file should coordinate the compiler rather than contain lexer, parser, or code-generation logic.

#### `src/cli/`

Contains command-line interface implementation.

**`cli.c`**

Responsible for:

- Processing CLI commands.
- Displaying help information.
- Displaying compiler version.
- Dispatching compilation requests.

**`args.c`**

Responsible for:

- Parsing command-line arguments.
- Identifying input files.
- Processing output options.
- Selecting the native compiler.
- Validating CLI options.

#### `src/frontend/`

Contains the complete TransLang frontend.

**`lexer.c`**

Responsible for lexical analysis.

- Read source characters.
- Identify keywords.
- Identify identifiers.
- Recognize literals.
- Recognize operators and punctuation.
- Track line and column positions.
- Generate tokens.
- Detect invalid characters.

**`parser.c`**

Responsible for syntax analysis.

- Consume tokens.
- Validate language grammar.
- Parse expressions.
- Parse statements.
- Parse functions.
- Construct AST nodes.
- Report syntax errors.

The initial parser should use recursive descent parsing with operator-precedence functions.

**`ast.c`**

Responsible for AST implementation.

- Define AST node construction.
- Manage AST node allocation.
- Represent expressions.
- Represent statements.
- Represent functions.
- Release AST memory.

**`semantic.c`**

Responsible for semantic analysis.

- Validate identifiers.
- Validate declarations.
- Perform type checking.
- Validate expressions.
- Validate function calls.
- Validate return statements.
- Detect invalid assignments.
- Detect invalid control-flow statements.

**`symbol_table.c`**

Responsible for maintaining symbol information.

A symbol may contain:

- Identifier name.
- Data type.
- Mutability.
- Initialization status.
- Symbol category.
- Scope association.

**`scope.c`**

Responsible for lexical scope management.

- Create scopes.
- Enter nested scopes.
- Exit scopes.
- Resolve identifiers.
- Detect duplicate declarations.
- Maintain parent-child scope relationships.

#### `src/backend/`

Contains native code-generation and compiler integration.

**`codegen.c`**

Responsible for generating C source code.

- Generate C headers.
- Generate function prototypes.
- Generate function definitions.
- Generate variable declarations.
- Generate expressions.
- Generate conditions.
- Generate loops.
- Generate return statements.
- Generate print operations.
- Handle C identifier mapping.
- Escape C string literals.

Code generation must operate on the validated AST rather than performing textual replacements on the original source.

**`compiler.c`**

Responsible for the overall backend compilation process.

- Select GCC or Clang.
- Prepare compiler arguments.
- Invoke the native compiler.
- Check the compilation result.
- Handle output executable paths.
- Manage temporary generated files.

**`process.c`**

Responsible for safely executing external processes.

On supported POSIX platforms, this can use:

- `fork()`
- `execvp()`
- `waitpid()`

It should avoid shell-based execution with concatenated user-controlled input.

#### `src/common/`

Contains shared utilities used throughout the compiler.

**`token.c`**

Contains token-related utility functions, such as token type names and token display helpers.

**`error.c`**

Contains compiler diagnostics.

- Error reporting.
- Warning reporting.
- Source location formatting.
- Error categorization.
- Diagnostic message formatting.

**`memory.c`**

Contains memory-management utilities.

- Allocation helpers.
- Allocation failure handling.
- Memory cleanup utilities.
- Optional allocation tracking during development.

**`file.c`**

Contains file-related utilities.

- Source file reading.
- File validation.
- File writing.
- Generated source management.
- Path handling.

#### `src/runtime/`

Contains TransLang runtime support.

The runtime is intended for functionality that requires support beyond direct C translation.

Initially, it may contain string helpers and other reusable runtime functions.

Avoid adding unnecessary runtime functionality when a language construct can be translated directly and safely into C.

### `include/`

Contains public header files for the compiler modules.

Header files should expose the necessary structures, enums, and function declarations.

Keep implementation details private whenever possible.

For example:

- `lexer.h` exposes lexer initialization and tokenization functions.
- `parser.h` exposes parser interfaces.
- `ast.h` exposes AST node types.
- `semantic.h` exposes semantic analysis interfaces.
- `codegen.h` exposes C generation interfaces.
- `compiler.h` exposes backend compilation interfaces.

### `tests/`

Contains unit tests and integration tests.

Tests are separated by compiler stage so that failures can be isolated.

- `lexer/`: Token recognition.
- `parser/`: Grammar and AST construction.
- `semantic/`: Types, scopes, and symbol resolution.
- `codegen/`: Correct C source generation.
- `integration/`: Complete compilation and execution.
- `spec/`: TransLang conformance fixtures and their expected output. These document behavior but are not executable tests until a compiler and test runner are added.

### `examples/`

Contains valid TransLang programs demonstrating language features.

These examples should also be usable as manual integration tests.

`examples/formatted_strings.tl` demonstrates formatted strings and explicit numeric conversions.

### `docs/`

Contains detailed language and implementation documentation.

- `LANGUAGE_SPEC.md`: Official TransLang syntax and behavior.
- `GRAMMAR.md`: EBNF grammar.
- `ARCHITECTURE.md`: Compiler architecture and internal design.

### `build/`

Contains generated compiler build artifacts.

This directory should not contain source files or user programs committed as part of the project.

### `Makefile`

Defines compiler build, test, cleanup, and installation targets.

---

# Language Specification

The initial TransLang language specification focuses on a statically typed procedural language.

## 1. Program Structure

Every executable TransLang program must contain exactly one entry-point function:

```
fn main() {
    print("Hello, TransLang!");
}
```

The entry point is:

```
fn main()
```

The compiler generates a native C `main()` function.

The TransLang `main` function should not accept parameters or declare a return type in the initial language version.

## 2. Data Types

The initial version supports four primitive types.

| TransLang type | C representation | Description |
|---|---|---|
| `int` | `int64_t` | Signed 64-bit integer |
| `float` | `double` | Double-precision floating-point number |
| `string` | `const char*` | Immutable string value |
| `bool` | `bool` | Boolean value |

Example:

```
fn main() {
    let age: int = 22;
    let height: float = 5.8;
    let name: string = "Tanvir";
    let active: bool = true;

    print(age);
    print(height);
    print(name);
    print(active);
}
```

## Numeric Conversions

Numeric conversions are explicit; TransLang does not silently convert between `int` and `float`. Use the type-named conversion expressions:

```
fn main() {
    let count: int = 7;
    let widened: float = float(count);
    let truncated: int = int(3.9);

    print(widened);
    print(truncated);
}
```

Conversion rules:

- `float(integer)` converts an `int` to a `float`. Since `float` is a 64-bit floating-point value, large integers may lose precision.
- `int(number)` accepts an `int` or `float`. Converting a `float` truncates toward zero (`int(-3.9)` is `-3`).
- A float-to-int conversion must produce a value representable by the signed 64-bit `int` type. A non-finite or out-of-range value reports a runtime conversion error.
- Other argument types, including `bool` and `string`, are rejected.
- Assignments, function arguments, returns, and mixed-type arithmetic do not insert implicit numeric conversions. Convert explicitly where needed, for example `float(count) + rate`.

The normative conversion rules are also documented in [`docs/LANGUAGE_SPEC.md`](docs/LANGUAGE_SPEC.md).

## 3. Variables

Variables are declared using `let`.

Syntax:

```
let variable_name: type = expression;
```

Example:

```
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

## 4. Constants

Constants are declared using `const`.

Syntax:

```
const constant_name: type = expression;
```

Example:

```
fn main() {
    const pi: float = 3.14159;
    const maximum: int = 100;

    print(pi);
    print(maximum);
}
```

Constants cannot be reassigned.

## 5. Operators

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
| `\|\|` | Logical OR |
| `!` | Logical NOT |

### Assignment operator

| Operator | Description |
|---|---|
| `=` | Assignment |

Example:

```
fn main() {
    let a: int = 10;
    let b: int = 20;

    let sum: int = a + b;
    let difference: int = b - a;
    let product: int = a * b;
    let quotient: int = b / a;

    print(sum);
    print(difference);
    print(product);
    print(quotient);
}
```

## 6. Operator Precedence

Operators should follow the following precedence rules.

| Priority | Operators | Associativity |
|---|---|---|
| Highest | Function calls, grouping | Left to right |
| 2 | `!`, unary `-` | Right to left |
| 3 | `*`, `/`, `%` | Left to right |
| 4 | `+`, `-` | Left to right |
| 5 | `<`, `>`, `<=`, `>=` | Left to right |
| 6 | `==`, `!=` | Left to right |
| 7 | `&&` | Left to right |
| Lowest | `\|\|` | Left to right |

Parentheses can explicitly control evaluation order.

## 7. Output

The initial output function is `print()`.

```
fn main() {
    print("Hello World");
    print(100);
    print(3.14);
    print(true);
}
```

Each call prints its value followed by a newline.

The initial implementation accepts exactly one argument.

## Formatted Strings

An `f` prefix enables interpolation inside a string literal:

```
fn main() {
    let name: string = "TransLang";
    let count: int = 3;

    print(f"{name} has {count} features.");
}
```

Each `{expression}` is evaluated once, from left to right, and replaced with that value's text. Interpolations accept expressions of type `int`, `float`, `bool`, or `string`; their text uses the same representation as `print`. Use `{{` and `}}` to include literal braces. An unmatched brace is a syntax error.

This initial feature is interpolation only. Python format specifications (such as `:.2f`) and conversion flags (such as `!r`) are not supported. See [`docs/GRAMMAR.md`](docs/GRAMMAR.md) for the grammar and [`docs/LANGUAGE_SPEC.md`](docs/LANGUAGE_SPEC.md) for the rules.

## 8. Conditional Statements

### If

```
fn main() {
    let age: int = 22;

    if age >= 18 {
        print("Adult");
    }
}
```

### If-Else

```
fn main() {
    let age: int = 16;

    if age >= 18 {
        print("Adult");
    } else {
        print("Minor");
    }
}
```

Conditions must evaluate to `bool`.

## 9. Loops

The initial loop construct is `while`.

```
fn main() {
    let i: int = 0;

    while i < 5 {
        print(i);
        i = i + 1;
    }
}
```

Loop-control statements:

```
break;
continue;
```

These statements are only valid inside loops.

## 10. Functions

Functions are declared using `fn`.

Syntax:

```
fn function_name(parameter: type) -> return_type {
    // Function body
}
```

Example:

```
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

Functions must be registered before semantic analysis of their bodies so that forward function references can eventually be supported.

---

# Compiler CLI

The compiler executable is named `tl`.

## Basic compilation

```bash
tl hello.tl
```

Expected behavior:

- Compile the specified source file.
- Generate C source code internally.
- Invoke the selected native compiler.
- Produce `t.out` in the current working directory.

## Custom output

```bash
tl hello.tl -o hello
```

Produces:

```text
hello
```

Execute:

```bash
./hello
```

## Select GCC

```bash
tl hello.tl --compiler gcc
```

## Select Clang

```bash
tl hello.tl --compiler clang
```

## Generate C without native compilation

```bash
tl hello.tl --emit-c
```

This option generates C source code without producing a native executable.

## Version

```bash
tl --version
```

## Help

```bash
tl --help
```

The exact option syntax and behavior should remain consistent across releases.

---

# Installation and Setup

## Prerequisites

The development environment requires:

- A C compiler (GCC or Clang).
- Make.
- Git.
- A POSIX-compatible environment for the initial process-management implementation.

For macOS, install Apple's command-line developer tools:

```bash
xcode-select --install
```

Check Clang:

```bash
clang --version
```

For Ubuntu:

```bash
sudo apt update
sudo apt install build-essential clang git make
```

Check GCC:

```bash
gcc --version
```

## Clone the repository

```bash
git clone <REPOSITORY_URL>
cd translang
```

## Build the compiler

```bash
make
```

## Run the compiler

```bash
./build/tl --version
```

The build output path should be documented consistently in the Makefile.

## Install the compiler

The installation target should make `tl` available through the system PATH.

For example, after a supported installation:

```bash
tl --version
```

A local development alternative is to add the build directory to PATH:

```bash
export PATH="$PWD/build:$PATH"
```

For permanent installation, use an appropriate system or user-local binary directory.

---

# Building the Compiler

The Makefile should provide the following targets:

| Target | Purpose |
|---|---|
| `make` | Build the compiler |
| `make all` | Build all default targets |
| `make clean` | Remove generated build artifacts |
| `make test` | Run the complete test suite |
| `make install` | Install the compiler |
| `make uninstall` | Remove the installed compiler |

Recommended compiler development flags:

```makefile
-std=c11
-Wall
-Wextra
-Wpedantic
-Werror
-g
```

For development, additional sanitizer builds are recommended:

```bash
-fsanitize=address,undefined
-fno-omit-frame-pointer
```

Sanitizers should be enabled in development and testing builds rather than necessarily in the distributed compiler binary.

---

# Code Generation

TransLang generates C source code from its validated AST.

The initial generated code targets standard C11.

## Example 1: Basic program

TransLang:

```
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

```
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

```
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

For example:

- TransLang integer values use a defined 64-bit representation.
- Boolean expressions must have consistent semantics.
- String literals must be correctly escaped.
- Constants must not be reassigned.
- Evaluation order must be preserved.
- Division-by-zero and overflow behavior must be explicitly defined.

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

The compiler should preserve useful GCC/Clang diagnostics and identify whether the failure occurred in generated C or in the TransLang frontend.

A failed compilation must not be reported as successful, and an existing output executable should not be accidentally replaced by a failed build.

---

# Testing

Testing is essential for compiler correctness.

TransLang uses a layered testing strategy.

## 1. Lexer tests

Test:

- Keywords.
- Identifiers.
- Integer literals.
- Floating-point literals.
- Strings.
- Boolean literals.
- Operators.
- Punctuation.
- Invalid characters.
- Line and column tracking.

## 2. Parser tests

Test:

- Variable declarations.
- Constant declarations.
- Arithmetic expressions.
- Operator precedence.
- Conditional statements.
- Loops.
- Function declarations.
- Function calls.
- Return statements.
- Invalid syntax.

## 3. Semantic tests

Test:

- Type compatibility.
- Undefined variables.
- Duplicate declarations.
- Scope resolution.
- Constant reassignment.
- Function argument validation.
- Return type validation.
- Numeric conversion argument types and float-to-int range checks.
- Rejection of implicit `int`/`float` conversions.
- Formatted-string interpolation types and malformed braces.
- Invalid loop-control statements.

## 4. Code generation tests

Test:

- Correct C headers.
- Correct type mapping.
- Correct expression generation.
- Correct function prototypes.
- Correct statement generation.
- String escaping.
- Identifier mapping.

## 5. Integration tests

An integration test should:

1. Create or select a `.tl` source file.
2. Compile it using `tl`.
3. Check the compiler exit status.
4. Execute the generated native executable.
5. Capture stdout and stderr.
6. Compare output against expected results.

Example:

```bash
tl examples/hello.tl
./t.out
```

Expected output:

```text
Hello, TransLang!
```

The test suite should verify both successful compilation and expected compilation failures.

---

# Development Guidelines

The following rules should be maintained throughout development.

### 1. Keep compiler stages independent

The lexer should not generate C code.

The parser should not perform backend compilation.

The semantic analyzer should not execute programs.

The code generator should not re-parse source text.

### 2. Use AST-based code generation

All code generation should operate on AST nodes that have passed semantic validation.

Avoid regular-expression-based or keyword-replacement-based transpilation.

### 3. Preserve source locations

Every token and relevant AST node should retain source location information.

This enables useful diagnostics throughout compilation.

### 4. Separate language semantics from C behavior

C is the backend, not the definition of TransLang.

Where C behavior differs from intended TransLang behavior, the compiler must implement the TransLang rules.

### 5. Keep the backend replaceable

The frontend should not depend directly on GCC or Clang.

A future backend should be able to consume the same validated frontend representation.

### 6. Keep the generated code inspectable

Provide a way to retain or emit generated C source for debugging and learning.

### 7. Follow consistent naming conventions

Recommended conventions:

- `snake_case` for C functions and variables.
- `PascalCase` for AST structure types.
- Uppercase names for enum constants.
- Descriptive filenames for compiler modules.

---

# Memory Management

Since TransLang is implemented in C, memory management is a critical responsibility.

The compiler will allocate memory for:

- Source buffers.
- Tokens.
- Token lexemes.
- AST nodes.
- AST child arrays.
- Symbol tables.
- Scope structures.
- Generated C buffers.
- Compiler diagnostics.

The initial implementation should establish explicit ownership rules.

Recommended practices:

1. Use clear allocation and deallocation responsibilities.
2. Provide AST destruction functions.
3. Release token and source buffers.
4. Release symbol-table entries when their scopes are destroyed.
5. Handle allocation failures.
6. Avoid returning pointers to temporary buffers.
7. Use AddressSanitizer and UndefinedBehaviorSanitizer during development.
8. Avoid memory leaks across repeated compilation requests if TransLang later supports compiling multiple files in one process.

An arena allocator can be considered later to simplify AST and compilation-lifetime memory management.

---

# Security Considerations

The native compilation backend executes an external compiler. It should be implemented carefully.

Important considerations:

- Never construct shell commands by concatenating untrusted input.
- Use process execution APIs with separate arguments.
- Validate input and output paths.
- Handle temporary files safely.
- Avoid writing generated files to unexpected locations.
- Check external compiler exit codes.
- Avoid silently overwriting existing executable files.
- Prevent generated identifiers from creating unintended C code.
- Escape all generated string literals correctly.
- Do not treat user-provided source text as trusted C code.

The generated C source should be derived from validated AST structures, not copied directly from arbitrary TransLang source fragments.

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
- Garbage collection.
- Concurrency and multithreading.
- Advanced standard library functionality.
- Direct LLVM IR generation.

These features may be introduced in later versions after the core language and compilation pipeline are stable.

Formatted strings currently support interpolation only; Python-style format specifications and conversion flags are intentionally outside this feature's scope.

---

# Future Roadmap

TransLang is intended to evolve beyond a basic C transpiler.

## Phase 1: Core Compiler

- [ ] Lexer implementation.
- [ ] Parser implementation.
- [ ] AST implementation.
- [ ] Semantic analysis.
- [ ] Symbol table.
- [ ] Scope management.
- [ ] Static type checking.
- [ ] C code generation.
- [ ] GCC integration.
- [ ] Clang integration.
- [ ] Native executable generation.
- [ ] CLI implementation.

## Phase 2: Language Expansion

- [ ] Arrays.
- [ ] Strings and string operations.
- [ ] Structs.
- [ ] Enums.
- [ ] For loops.
- [ ] Additional operators.
- [ ] Multiple return-related capabilities.
- [ ] Module and import system.
- [ ] Improved standard library.

## Phase 3: Advanced Compiler Features

- [ ] Intermediate Representation (IR).
- [ ] Constant folding.
- [ ] Dead code elimination.
- [ ] Control-flow analysis.
- [ ] Better diagnostic messages.
- [ ] Debug information.
- [ ] Optimized compilation.
- [ ] Cross-compilation support.

## Phase 4: Alternative Backend

- [ ] LLVM integration.
- [ ] Direct LLVM IR generation.
- [ ] Native backend architecture.
- [ ] Multiple target architectures.
- [ ] Advanced optimization pipeline.

## Phase 5: Developer Experience

- [ ] TransLang formatter.
- [ ] Language syntax highlighting.
- [ ] Editor integration.
- [ ] Language Server Protocol (LSP).
- [ ] Documentation website.
- [ ] Package management.
- [ ] Build system for multi-file projects.

---

# Contributing

Contributions, suggestions, bug reports, and improvements are welcome.

When contributing:

1. Follow the existing project architecture.
2. Keep frontend and backend responsibilities separate.
3. Add tests for new language features.
4. Update the language specification when syntax or semantics change.
5. Avoid introducing unnecessary dependencies.
6. Document compiler behavior and breaking changes.
7. Ensure the compiler builds without warnings under the project's configured development flags.

For substantial language changes, discuss the proposed syntax and semantics before implementation.

---

# License

Choose and document an open-source license before distributing the project.

---

## Project Philosophy

TransLang aims to demonstrate how a programming language can be designed and implemented from the ground up while leveraging existing compiler infrastructure.

The language frontend, grammar, type system, semantic rules, and compilation workflow belong to TransLang.

GCC and Clang are compilation backends, not substitutes for the language implementation.

**Write the language. Build the compiler. Generate native code.**

**TransLang — TL.**