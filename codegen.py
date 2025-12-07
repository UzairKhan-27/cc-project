# src/codegen.py

def to_python(tac):
    """Convert TAC list into Python code."""
    lines = []

    for instr in tac:
        op = instr[0]

        if op == "assign":
            _, var, val = instr
            lines.append(f"{var} = {val}")

        elif op == "print":
            _, args = instr
            args_str = ", ".join(args)
            lines.append(f"print({args_str})")

        elif op == "if":
            _, cond, then_tac, else_tac = instr
            lines.append(f"if {cond}:")
            for line in to_python(then_tac).splitlines():
                lines.append("    " + line)
            if else_tac:
                lines.append("else:")
                for line in to_python(else_tac).splitlines():
                    lines.append("    " + line)

        elif op == "for":
            _, var, start, end, step, body_tac = instr
            lines.append(f"for {var} in range({start}, {end}+1, {step}):")
            for line in to_python(body_tac).splitlines():
                lines.append("    " + line)

    return "\n".join(lines)

