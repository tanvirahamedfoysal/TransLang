# TransLang Language Specification

This document defines the initial TransLang language. The compiler implementation is written in Python; TransLang source is parsed and translated to C.

## Program and functions

A program contains function declarations and exactly one entry point:

```translang
fn add(left: int, right: int) -> int {
    return left + right;
}

fn main() {
    print(add(10, 20));
}
```

`main` must have the signature `fn main()` with no parameters or return type. Every other function must declare one of the four value types as its return type. Its body must return a value of that type on every path. Function signatures are registered before bodies are analyzed, so forward calls are valid. Functions without return values are not supported.

## Types and declarations

| TransLang type | Meaning | C representation |
|---|---|---|
| `int` | Signed 64-bit integer | `int64_t` |
| `float` | Double-precision floating point | `double` |
| `string` | Immutable string | `const char *` |
| `bool` | Boolean | `bool` |

Variables use `let` and are mutable. Constants use `const` and cannot be reassigned. Both require a type annotation and initializer:

```translang
let score: float = 95.5;
const limit: int = 100;
```

Declarations are visible from their declaration to the end of their lexical scope. Duplicate names in one scope are errors. A nested scope may shadow an outer variable.

Mutable numeric variables support compound assignment with `+=`, `-=`, `*=`,
`/=`, and `%=`. These apply the corresponding arithmetic operation and store
the result; `%=` is limited to `int`, just like `%`. Compound assignment
requires matching numeric operand types and follows the same checked integer
overflow and division-by-zero behavior as the corresponding arithmetic
operator. Constants and non-numeric variables cannot use compound assignment.

## Numeric conversions

Conversions are explicit; assignments, calls, returns, and operators do not insert numeric conversions:

```translang
let count: int = 7;
let widened: float = float(count);
let truncated: int = int(-3.9);
```

`float(value)` accepts `int` or `float`. Converting an integer follows binary64 rounding and may lose precision for large values. `int(value)` accepts `int` or `float`; floating-point values are truncated toward zero. Float-to-int conversion fails at runtime if the value is non-finite or its truncated result is outside the signed 64-bit range. `bool` and `string` are not numeric conversion inputs.

## Expressions and operators

| Precedence (high to low) | Operators | Associativity |
|---|---|---|
| 1 | Function calls, grouping | Left to right |
| 2 | `!`, unary `-` | Right to left |
| 3 | `*`, `/`, `%` | Left to right |
| 4 | `+`, `-` | Left to right |
| 5 | `<`, `>`, `<=`, `>=` | Left to right |
| 6 | `==`, `!=` | Left to right |
| 7 | `&&` | Left to right |
| 8 | `||` | Left to right |

Arithmetic requires operands of the same numeric type. `%` accepts only `int`. Equality accepts two operands of the same type; string equality compares contents. Ordering comparisons accept matching numeric operands. Logical operators and conditions require `bool`. There are no implicit `int`/`float` conversions.

Signed integer overflow, integer division or modulo by zero, `INT64_MIN / -1`, and integer negation of `INT64_MIN` are runtime errors. Integer division truncates toward zero; modulo has the sign of the dividend. Float division by zero is a runtime error. Other floating-point arithmetic uses the host C implementation's binary64 behavior.

## Output

`print(expression)` accepts exactly one `int`, `float`, `string`, or `bool` expression and prints it followed by a newline. Integer output is signed base-10. Float output uses C's `%.17g` representation. Strings print without quotes; booleans print as lowercase `true` or `false`.

## Formatted strings

Formatted strings begin with `f"` and interpolate expressions inside braces:

```translang
let name: string = "TransLang";
let count: int = 3;
print(f"{name} has {count} features.");
print(f"Braces: {{literal}}");
```

An interpolation accepts an expression of any primitive type. Each expression is evaluated once, from left to right, and converted using the same textual representation as `print`, without adding a newline. `{{` and `}}` produce literal braces. A single unmatched brace is a syntax error.

This is interpolation only, not full Python f-string compatibility. Format specifications such as `:.2f`, conversion flags such as `!r`, and nested formatted strings are unsupported.

String literals support `\"`, `\\`, `\n`, `\r`, and `\t`. Newlines cannot occur literally inside a quoted string. Line comments begin with `//`.

## Statements and control flow

Supported statements are variable and constant declarations, assignment, `print`, blocks, `if`/`else`, `while`, range-based `for`, `break`, `continue`, and `return`.

Conditions must be boolean. A `for` loop iterates over an integer range: `start..end` includes `start` and excludes `end`, while `start..=end` includes both endpoints. The range endpoints are evaluated once, from left to right, before iteration. The loop variable is an immutable `int` scoped to the loop body. Ranges iterate upward by one; a range whose start is greater than or equal to its end is empty when exclusive, and a range whose start is greater than its end is empty when inclusive. `break` and `continue` are valid only inside loops. `return` requires a value in non-entry functions and is not allowed in `main`.
