with open('frontend/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

in_string = None
escape = False
stack = []

for line_idx, line in enumerate(lines, 1):
    for col_idx, ch in enumerate(line, 1):
        if escape:
            escape = False
            continue
        if ch == '\\':
            escape = True
            continue
        if in_string:
            if ch == in_string:
                in_string = None
            continue
        if ch in ('\'', '"', '`'):
            in_string = ch
            continue
        if ch == '/' and col_idx < len(line) and line[col_idx] == '/':
            # single line comment
            break
        if ch == '(':
            stack.append((line_idx, col_idx, line.strip()))
        elif ch == ')':
            if not stack:
                print(f"Extra closing ')' found at line {line_idx}:{col_idx} -> {line.strip()}")
            else:
                stack.pop()

if stack:
    print(f"Unclosed '(' remaining: {len(stack)}")
    for item in stack[:5]:
        print(f"  Line {item[0]}:{item[1]} -> {item[2]}")
