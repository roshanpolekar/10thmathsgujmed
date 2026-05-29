x = 'test'
# Test the exact regex pattern from compile_to_html.py
result = f'/\\\\begin\\{\\{tabular\\}\\{\\{([^}}]*)\\}\\}\\s*([\\s\\S]*?)\\\\end\\{\\{tabular\\}\\}/g'
print('Result:', repr(result))
