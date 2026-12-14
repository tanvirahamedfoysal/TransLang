from translang.common.source import SourceFile
from translang.frontend import ast
from translang.frontend.lexer import Lexer
from translang.frontend.parser import Parser


def test_declarations_assignments_and_control_flow_parse() -> None:
    text = """
    fn main() {
        let count: int = 0;
        const limit: int = 2;
        while count < limit {
            if count == 0 {
                count = count + 1;
            } else {
                break;
            }
        }
    }
    """
    source = SourceFile("statements.tl", text)
    program = Parser(Lexer(source).tokenize(), source).parse()

    assert len(program.functions) == 1
    body = program.functions[0].body.statements
    assert isinstance(body[0], ast.VariableDecl)
    assert body[0].mutable
    assert isinstance(body[1], ast.VariableDecl)
    assert not body[1].mutable
    assert isinstance(body[2], ast.WhileStmt)

def test_exclusive_and_inclusive_for_ranges_parse() -> None:
    source = SourceFile(
        "for.tl",
        "fn main() { for i in 0..10 { print(i); } "
        "for j in 1..=3 { print(j); } }",
    )
    program = Parser(Lexer(source).tokenize(), source).parse()
    exclusive, inclusive = program.functions[0].body.statements

    assert isinstance(exclusive, ast.ForStmt)
    assert exclusive.variable == "i"
    assert not exclusive.inclusive
    assert isinstance(inclusive, ast.ForStmt)
    assert inclusive.variable == "j"
    assert inclusive.inclusive


def test_compound_assignments_parse_with_their_operators() -> None:
    source = SourceFile(
        "assignments.tl",
        "fn main() { let x: int = 1; "
        "x += 2; x -= 1; x *= 3; x /= 2; x %= 2; }",
    )
    program = Parser(Lexer(source).tokenize(), source).parse()
    assignments = program.functions[0].body.statements[1:]

    assert [statement.operator for statement in assignments] == [
        "+=",
        "-=",
        "*=",
        "/=",
        "%=",
    ]


def test_line_comment_is_ignored_by_parser() -> None:
    source = SourceFile(
        "comment.tl",
        "fn main() { // comment\n print(\"ok\"); }\n",
    )
    program = Parser(Lexer(source).tokenize(), source).parse()

    assert len(program.functions[0].body.statements) == 1
