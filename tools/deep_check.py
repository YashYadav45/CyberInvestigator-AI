import re

with open('frontend/app.js', 'r', encoding='utf-8') as f:
    text = f.read()

# Check matched quotes, templates, braces, parens
counts = {
    '(': text.count('(') - text.count(')'),
    '[': text.count('[') - text.count(']'),
    '{': text.count('{') - text.count('}')
}

print("Balance delta (0 is balanced):", counts)

# Check for unescaped backticks
backticks = text.count('`')
print("Backtick count (should be even):", backticks, "Even?", backticks % 2 == 0)

# Check for event listener attachments
listeners = re.findall(r'addEventListener\([\'"](\w+)[\'"]', text)
print(f"Total event listeners registered: {len(listeners)}")

# Check DOM elements queried with $('#...')
ids = re.findall(r"\$\('#([\w-]+)'\)", text)
print(f"Total ID lookups: {len(ids)}")

with open('frontend/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

missing_ids = []
for el_id in set(ids):
    if f'id="{el_id}"' not in html and f"id='{el_id}'" not in html:
        missing_ids.append(el_id)

print(f"Missing IDs in HTML: {missing_ids}")
