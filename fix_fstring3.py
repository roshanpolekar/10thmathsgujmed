content = open('compile_to_html.py', 'r', encoding='utf-8').read()
lines = content.split('\n')
line = lines[1229]

print('Original:', repr(line))

# Find all positions where we have \} (backslash followed by single close brace)
# In the repr, \\} means the file has \} (one backslash + one brace)
# We need to find \} that is NOT followed by another }
# In the actual string, \} is represented as a single backslash followed by }
import re
# Find all \} patterns
for m in re.finditer(r'\\(?=\}(?!\}))', line):
    pos = m.start()
    print(f'  Found \\}} at pos {pos}, context: ...{line[max(0,pos-3):pos+4]}...')

# Now fix: replace each \} (backslash + single }) with \}} (backslash + double })
fixed = re.sub(r'\\(?=\}(?!\}))', r'\\}}', line)
print('Fixed:', repr(fixed))

# Verify
remaining = [(m.start(), m.group()) for m in re.finditer(r'\\(?=\}(?!\}))', fixed)]
print(f'Remaining issues: {len(remaining)}')

# Write back
lines[1229] = fixed
content = '\n'.join(lines)
open('compile_to_html.py', 'w', encoding='utf-8').write(content)
print('File updated')
