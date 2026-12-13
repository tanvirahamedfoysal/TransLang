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


def test_line_comment_is_ignored_by_parser() -> None:
    source = SourceFile(
        "comment.tl",
        "fn main() { // comment\n print(\"ok\"); }\n",
    )
    program = Parser(Lexer(source).tokenize(), source).parse()

    assert len(program.functions[0].body.statements) == 1
