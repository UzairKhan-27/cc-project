# src/repl.py
import sys
from src.lexer import tokenize
from src.parser import Parser
from src.semantic import SemanticAnalyzer
from src.optimize import fold_program
from src.tac import TACEmitter
from src.codegen import to_python

def run_file(path):
    with open(path) as f:
        text = f.read()

    # Lexical + Parsing
    tokens = tokenize(text)
    ast = Parser(tokens).parse()

    # Semantic Analysis
    SemanticAnalyzer().analyze(ast)

    # Optimization
    ast = fold_program(ast)

    # TAC Generation
    tac = TACEmitter().emit(ast)
    print("=== TAC ===")
    for instr in tac:
        print(instr)

    # Python Code Generation
    py_code = to_python(tac)
    print("\n=== Python Code ===")
    print(py_code)

    # Program Execution
    print("\n=== Program Output ===")
    exec(py_code, {"__builtins__": __builtins__})

if __name__ == "__main__":
    run_file(sys.argv[1])

