import re

with open('frontend/app.js', 'r', encoding='utf-8') as f:
    code = f.read()

# Let's inspect all function signatures
funcs = re.findall(r'function\s+([a-zA-Z0-9_]+)\s*\(([^)]*)\)', code)
print(f"Declared named functions: {len(funcs)}")

# Let's check for any remaining syntax anomalies like '>;' or ';:'
suspicious = re.findall(r'.{0,20}[&<>;]{2,}.{0,20}', code)
print("Suspicious punctuation sequences:")
for s in suspicious[:10]:
    if not ('&&' in s or '&bull;' in s or '&amp;' in s or '&lt;' in s or '&gt;' in s or '&quot;' in s or '&#39;' in s):
        print("  ->", repr(s))

print("Verification complete.")
