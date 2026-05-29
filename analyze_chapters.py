import os
import re
import json
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ocr_dir = 'ocr_output'
exercises = []
examples = []
chapter_starts = {}

for page_num in range(1, 243):
    page_file = os.path.join(ocr_dir, f'page_{page_num}.md')
    if not os.path.exists(page_file):
        continue
    with open(page_file, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # Look for chapter headings
    for match in re.finditer(r'પ્રકરણ\s*(\d+)', text):
        ch = match.group(1)
        if ch not in chapter_starts:
            chapter_starts[ch] = page_num
    
    # Look for exercise headers
    for match in re.finditer(r'સ્વાધ્યાય\s*([\d\.A-Za-z\s]+)', text):
        ex_id = match.group(1).strip()
        exercises.append({"page": page_num, "exercise": ex_id})
    
    # Look for example headers
    for match in re.finditer(r'ઉદાહરણ\s*(\d+)', text):
        ex_id = match.group(1).strip()
        examples.append({"page": page_num, "example": ex_id})

print("=" * 60)
print("CHAPTER STRUCTURE ANALYSIS")
print("=" * 60)

print("\n--- Chapters Found ---")
for ch, pg in sorted(chapter_starts.items(), key=lambda x: int(x[0])):
    print(f"  પ્રકરણ {ch}: starts at page {pg}")

print(f"\n--- Exercises (સ્વાધ્યાય) Found: {len(exercises)} ---")
for e in exercises:
    print(f"  Page {e['page']}: સ્વાધ્યાય {e['exercise']}")

print(f"\n--- Examples (ઉદાહરણ) Found: {len(examples)} ---")
for e in examples:
    print(f"  Page {e['page']}: ઉદાહરણ {e['example']}")

# Save structured data
result = {
    "chapters": chapter_starts,
    "exercises": exercises,
    "examples": examples
}
with open("chapter_structure.json", "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"\nSaved to chapter_structure.json")
