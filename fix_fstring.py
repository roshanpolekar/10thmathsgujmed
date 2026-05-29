import re

content = open('compile_to_html.py', 'r', encoding='utf-8').read()
lines = content.split('\n')
line = lines[1229]  # 0-indexed line 1230
print('Line 1230:', repr(line))

# Find all positions of \\} (backslash followed by close brace)
for i in range(len(line) - 1):
    if line[i] == '\\' and line[i+1] == '}':
        print(f'  Found \\}} at position {i}')
        # Check if it's already \\}}
        if i+2 < len(line) and line[i+2] == '}':
            print(f'    Already has }} after it (\\\\}})')
        else:
            print(f'    Needs fix: change to \\\\}}')
