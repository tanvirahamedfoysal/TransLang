# TransLang Compiler Architecture

TransLang is implemented as a Python package under `src/translang/`. The command-line entry point coordinates a staged compilation pipeline:

1. `common/source.py` reads source text and provides locations and spans.
2. `frontend/lexer.py` converts source characters into tokens.
3. `frontend/parser.py` constructs dataclass-based AST nodes.
4. `frontend/semantic.py` resolves symbols and validates types and control flow.
5. `backend/codegen.py` translates the validated AST into C11.
6. `backend/process.py` invokes GCC or Clang using an argument list, never a shell command.
7. `backend/compiler.py` coordinates stages and protects existing output files from failed builds.

The frontend depends only on Python's standard library. The generated native executable links the C runtime support in `runtime/runtime.c` when needed and does not depend on the Python package.
