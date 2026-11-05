with open('frontend/app.js', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total lines: {len(lines)}")

# Check for obvious syntax red flags
for i, line in enumerate(lines, 1):
    # Check for html entities mistakenly left in JS like &gt;, &lt;, etc.
    if '&gt;' in line or '&lt;' in line or '&amp;' in line:
        # Check if outside string or in suspicious place
        stripped = line.strip()
        if not (stripped.startswith('//') or stripped.startswith('*') or "'" in stripped or '"' in stripped or '`' in stripped):
            print(f"Suspicious entity at line {i}: {stripped}")
    if '>;' in line:
        print(f"Suspicious '>;' at line {i}: {line.strip()}")
    if '<;' in line:
        print(f"Suspicious '<;' at line {i}: {line.strip()}")
    if '&;' in line:
        print(f"Suspicious '&;' at line {i}: {line.strip()}")

print("Done checking suspicious sequences.")
