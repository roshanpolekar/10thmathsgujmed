content = open('compile_to_html.py', 'r', encoding='utf-8').read()
lines = content.split('\n')
line = lines[1229]

# Fix: replace each \} (backslash + single close brace) with \}} (backslash + double close brace)
# But only when it's not already \\}}
import re
# Find all \} that are NOT followed by another }
fixed = re.sub(r'\\(?=\}(?!\}))', r'\\}}', line)
# But this would also match \\} inside \\}} - let me be more precise
# Actually, let me just manually fix the 5 positions
print('Original:', repr(line))

# The positions are 56, 73, 76, 115, 118
# Let me verify by looking at context
for pos in [56, 73, 76, 115, 118]:
    print(f'  Pos {pos}: ...{line[max(0,pos-5):pos+5]}...')

# Fix by replacing \} with \}} at each position
chars = list(line)
for pos in sorted([56, 73, 76, 115, 118], reverse=True):
    # Check it's \} not \\}}
    assert chars[pos] == '}' and chars[pos-1] == '\\'
    if pos+1 < len(chars) and chars[pos+1] == '}':
        print(f'  Pos {pos}: already has double }}')
    else:
        chars.insert(pos+1, '}')  # Add an extra }

fixed_line = ''.join(chars)
print('Fixed:', repr(fixed_line))

# Verify no more single } after \
import re
remaining = [(m.start(), m.group()) for m in re.finditer(r'\\(?=\}(?!\}))', fixed_line)]
print(f'Remaining issues: {remaining}')

# Write back
lines[1229] = fixed_line
content = '\n'.join(lines)
open('compile_to_html.py', 'w', encoding='utf-8').write(content)
print('File updated')
