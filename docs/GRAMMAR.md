# TransLang Grammar

The following EBNF describes the initial TransLang syntax. Lexical productions are case-sensitive. Whitespace and `//` line comments are ignored between tokens.

```ebnf
program             = { function-declaration }, EOF ;

function-declaration = "fn", identifier, "(", [ parameters ], ")",
                       [ "->", type ], block ;
parameters          = parameter, { ",", parameter } ;
parameter           = identifier, ":", type ;
type                = "int" | "float" | "string" | "bool" ;

block               = "{", { statement }, "}" ;
statement           = variable-declaration
                    | assignment
                    | expression-statement
                    | if-statement
                    | while-statement
                    | for-statement
                    | "break", ";"
                    | "continue", ";"
                    | return-statement
                    | block ;

variable-declaration = ("let" | "const"), identifier, ":", type,
                       "=", expression, ";" ;
assignment          = identifier, ("=" | "+=" | "-=" | "*=" | "/=" | "%="),
                      expression, ";" ;
expression-statement = expression, ";" ;
if-statement        = "if", expression, block, [ "else", block ] ;
while-statement     = "while", expression, block ;
for-statement       = "for", identifier, "in", expression,
                      (".." | "..="), expression, block ;
return-statement    = "return", [ expression ], ";" ;

expression          = logical-or ;
logical-or          = logical-and, { "||", logical-and } ;
logical-and         = equality, { "&&", equality } ;
equality            = comparison, { ("==" | "!="), comparison } ;
comparison          = addition, { ("<" | "<=" | ">" | ">="), addition } ;
addition            = multiplication, { ("+" | "-"), multiplication } ;
multiplication      = unary, { ("*" | "/" | "%"), unary } ;
unary               = ("!" | "-"), unary | primary ;
primary             = literal
                    | identifier, [ "(", [ arguments ], ")" ]
                    | "(", expression, ")"
                    | formatted-string ;
arguments           = expression, { ",", expression } ;

literal             = integer-literal | float-literal | string-literal
                    | "true" | "false" ;
formatted-string    = "f", string-body ;
string-literal      = quoted-string ;
string-body         = '"', { formatted-part }, '"' ;
formatted-part      = formatted-text | "{{" | "}}" | interpolation ;
interpolation       = "{", expression, "}" ;
quoted-string       = '"', { string-character | escape-sequence }, '"' ;
escape-sequence     = '\"' | '\\' | '\n' | '\r' | '\t' ;
identifier          = letter, { letter | digit | "_" } ;
integer-literal     = digit, { digit } ;
float-literal       = digit, { digit }, ".", digit, { digit },
                      [ exponent ]
                    | digit, { digit }, exponent ;
exponent            = ("e" | "E"), [ "+" | "-" ], digit, { digit } ;
```

The `int(...)` and `float(...)` conversions use the ordinary call syntax. Semantic analysis restricts them to one numeric argument and applies the rules in [the language specification](LANGUAGE_SPEC.md#numeric-conversions).

`formatted-text` consists of string characters and supported escape sequences, excluding unescaped braces and the terminating quote. Interpolation expressions use the ordinary expression grammar. Format specifications (`:`) and conversion flags (`!`) are not part of the grammar.

Precedence, associativity, type restrictions, numeric overflow behavior, and the required `main` signature are normative in [the language specification](LANGUAGE_SPEC.md).
