"""
generate_teaching.py - AI-Powered Gujarati Math Teaching Content Generator
===========================================================================

Reads OCR'd textbook pages, groups them by chapter, and generates
detailed teacher-like explanations using the Gemini API.

Usage:
    python generate_teaching.py                    # Process all chapters
    python generate_teaching.py 1                  # Process chapter 1 only
    python generate_teaching.py 1 5                # Process chapters 1 through 5
    python generate_teaching.py --paid             # Use paid tier (faster)
"""

import os
import sys
import time
import re
import google.generativeai as genai
import requests
import json

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# ── Configuration ──────────────────────────────────────────────────────

MODEL_NAME = "models/gemini-2.5-flash"
OCR_DIR = "ocr_output"
OUTPUT_DIR = "teaching_output"
FREE_TIER_DELAY = 4.5
PAID_TIER_DELAY = 0.5

# ── Chapter Structure ──────────────────────────────────────────────────
# Each chapter maps to page ranges and exercise IDs.
# Pages are the OCR'd pages that belong to that chapter (exercises + examples).
# Answer pages contain the official answers for verification.

CHAPTERS = [
    {
        "id": "01",
        "name": "વાસ્તવિક સંખ્યાઓ",
        "name_en": "Real Numbers",
        "sections": [
            {"id": "1.1", "pages": list(range(11, 17))},
            {"id": "1.2", "pages": list(range(18, 20))},
        ],
        "answer_pages": [231],
    },
    {
        "id": "02",
        "name": "બહુપદીઓ",
        "name_en": "Polynomials",
        "sections": [
            {"id": "2.1", "pages": list(range(20, 27))},
            {"id": "2.2", "pages": list(range(28, 31))},
        ],
        "answer_pages": [231],
    },
    {
        "id": "03",
        "name": "બે ચલમાં રેખીય સમીકરણોની જોડ",
        "name_en": "Pair of Linear Equations in Two Variables",
        "sections": [
            {"id": "3.1", "pages": list(range(33, 37))},
            {"id": "3.2", "pages": list(range(37, 42))},
            {"id": "3.3", "pages": list(range(42, 43))},
        ],
        "answer_pages": [232],
    },
    {
        "id": "04",
        "name": "દ્વિઘાત સમીકરણ",
        "name_en": "Quadratic Equations",
        "sections": [
            {"id": "4.1", "pages": list(range(44, 48))},
            {"id": "4.2", "pages": list(range(48, 52))},
            {"id": "4.3", "pages": list(range(53, 56))},
        ],
        "answer_pages": [233],
    },
    {
        "id": "05",
        "name": "સમાંતર શ્રેણી",
        "name_en": "Arithmetic Progressions",
        "sections": [
            {"id": "5.1", "pages": list(range(57, 59))},
            {"id": "5.2", "pages": list(range(59, 65))},
            {"id": "5.3a", "pages": [67, 68, 69, 70]},
            {"id": "5.3b", "pages": [71, 72]},
        ],
        "answer_pages": [234, 235],
    },
    {
        "id": "06",
        "name": "ત્રિકોણ",
        "name_en": "Triangles",
        "sections": [
            {"id": "6.1", "pages": list(range(78, 79))},
            {"id": "6.2", "pages": list(range(82, 84))},
            {"id": "6.3", "pages": list(range(89, 94))},
        ],
        "answer_pages": [235],
    },
    {
        "id": "07",
        "name": "યામ ભૂમિતિ",
        "name_en": "Coordinate Geometry",
        "sections": [
            {"id": "7.1", "pages": list(range(97, 102))},
            {"id": "7.2", "pages": list(range(102, 107))},
        ],
        "answer_pages": [236],
    },
    {
        "id": "08",
        "name": "ત્રિકોણમિતિનો પરિચય",
        "name_en": "Introduction to Trigonometry",
        "sections": [
            {"id": "8.1", "pages": list(range(108, 116))},
            {"id": "8.2", "pages": list(range(120, 122))},
            {"id": "8.3", "pages": list(range(123, 126))},
        ],
        "answer_pages": [236],
    },
    {
        "id": "09",
        "name": "ત્રિકોણમિતિના કેટલાંક ઉપયોગો",
        "name_en": "Some Applications of Trigonometry",
        "sections": [
            {"id": "9.1", "pages": list(range(129, 135))},
        ],
        "answer_pages": [237],
    },
    {
        "id": "10",
        "name": "વર્તુળ",
        "name_en": "Circles",
        "sections": [
            {"id": "10.1", "pages": list(range(140, 142))},
            {"id": "10.2", "pages": list(range(142, 145))},
        ],
        "answer_pages": [237],
    },
    {
        "id": "11",
        "name": "રચનાઓ",
        "name_en": "Constructions",
        "sections": [
            {"id": "11.1", "pages": list(range(147, 150))},
        ],
        "answer_pages": [237],
    },
    {
        "id": "12",
        "name": "વર્તુળ સંબંધિત ક્ષેત્રફળ",
        "name_en": "Areas Related to Circles",
        "sections": [
            {"id": "12.1", "pages": list(range(153, 157))},
            {"id": "12.2", "pages": list(range(157, 160))},
        ],
        "answer_pages": [238],
    },
    {
        "id": "13",
        "name": "પૃષ્ઠફળ અને ઘનફળ",
        "name_en": "Surface Areas and Volumes",
        "sections": [
            {"id": "13.1", "pages": list(range(162, 171))},
            {"id": "13.2", "pages": list(range(172, 175))},
            {"id": "13.3", "pages": list(range(181, 185))},
        ],
        "answer_pages": [238, 239],
    },
    {
        "id": "14",
        "name": "આંકડાશાસ્ત્ર અને સંભાવના",
        "name_en": "Statistics and Probability",
        "sections": [
            {"id": "14.1", "pages": list(range(188, 198))},
        ],
        "answer_pages": [239],
    },
    {
        "id": "A1",
        "name": "પરિશિષ્ટ A1 - અવિભાજ્ય સંખ્યા અને ગાણિતિક કથન",
        "name_en": "Appendix A1 - Proofs & Mathematical Reasoning",
        "sections": [
            {"id": "A1.1", "pages": list(range(200, 206))},
            {"id": "A1.2", "pages": list(range(206, 207))},
            {"id": "A1.3", "pages": list(range(208, 212))},
            {"id": "A1.4", "pages": list(range(213, 215))},
            {"id": "A1.5", "pages": list(range(215, 217))},
            {"id": "A1.6", "pages": list(range(217, 221))},
        ],
        "answer_pages": [240, 241],
    },
    {
        "id": "A2",
        "name": "પરિશિષ્ટ A2 - ગાણિતિક મોડેલિંગ",
        "name_en": "Appendix A2 - Mathematical Modelling",
        "sections": [
            {"id": "A2.1", "pages": list(range(221, 226))},
            {"id": "A2.2", "pages": list(range(226, 230))},
            {"id": "A2.3", "pages": list(range(229, 231))},
        ],
        "answer_pages": [241],
    },
]


# ── Helper Functions ───────────────────────────────────────────────────

def get_api_keys():
    """Read all Gemini API keys from .env file."""
    keys = []
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("Germini_api") and "=" in line:
                    parts = line.split("=", 1)
                    key = parts[1].strip().strip('"').strip("'")
                    if key:
                        keys.append(key)
    return keys


def get_deepseek_api_key():
    """Read DeepSeek API key from .env file."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("Deekseek_api") and "=" in line:
                    parts = line.split("=", 1)
                    key = parts[1].strip().strip('"').strip("'")
                    if key:
                        return key
    return None


def read_ocr_page(page_num):
    """Read a single OCR'd page. Returns content or None if not available."""
    page_file = os.path.join(OCR_DIR, f"page_{page_num}.md")
    if os.path.exists(page_file):
        with open(page_file, "r", encoding="utf-8") as f:
            return f.read().strip()
    return None


def collect_section_content(section):
    """Collect all available OCR'd pages for a section."""
    parts = []
    for page_num in section["pages"]:
        content = read_ocr_page(page_num)
        if content:
            parts.append(f"--- પાનું {page_num} ---\n{content}")
    return "\n\n".join(parts)


def collect_answer_content(answer_pages, chapter_id):
    """Collect answer key content for a chapter, filtering to relevant exercises."""
    parts = []
    for page_num in answer_pages:
        content = read_ocr_page(page_num)
        if content:
            parts.append(content)
    return "\n\n".join(parts) if parts else ""


def build_teaching_prompt(chapter, section_content, answer_content):
    """Build the Gemini prompt for generating teaching content."""
    
    prompt = f"""તમે એક અનુભવી, ધીરજવાન ગુજરાતી ગણિતના શિક્ષક છો. તમે ધોરણ 10 ની વિદ્યાર્થિનીને ગણિત શીખવાડો છો.

નીચે ધોરણ 10 ના ગણિત પુસ્તકનું "પ્રકરણ {chapter['id']}: {chapter['name']}" નું OCR કરેલું લખાણ આપેલું છે. આ લખાણમાં ઉદાહરણો (solved examples) અને સ્વાધ્યાય (exercises) ના પ્રશ્નો છે.

તમારે આ બધા પ્રશ્નો અને ઉદાહરણોના **વિગતવાર ઉકેલ** ગુજરાતીમાં લખવાના છે, જેમ કે એક શિક્ષક વિદ્યાર્થીને સમજાવે.

📋 **નિયમો:**

1. **ભાષા**: સંપૂર્ણ ગુજરાતીમાં લખો. ગણિતીય પરિભાષા ગુજરાતીમાં વાપરો.
2. **ગણિત ફોર્મેટિંગ**: બધા સમીકરણો, સૂત્રો, અપૂર્ણાંકો, ચોરસમૂળ LaTeX માં લખો. Inline: \\( ... \\) અને Display: \\[ ... \\]
3. **પગલે-પગલે ઉકેલ**: દરેક પ્રશ્નનો ઉકેલ પગલે-પગલે (step-by-step) આપો. દરેક પગલું શા માટે છે તે સમજાવો.
4. **ખ્યાલ સમજાવો**: ઉકેલ પહેલાં, તે વિષયનો મૂળભૂત ખ્યાલ ટૂંકમાં સમજાવો.
5. **સામાન્ય ભૂલો**: વિદ્યાર્થીઓ જે ભૂલો કરે છે તે દર્શાવો.
6. **ટિપ્સ**: ઝડપી ગણતરી માટેની ટિપ્સ આપો.
7. **હૂંફાળો સ્વર**: પ્રોત્સાહક અને મૈત્રીપૂર્ણ ભાષા વાપરો, જેમ કે "ચાલો સમજીએ", "ખૂબ સરળ છે", "ચિંતા ન કરો".
8. **ફોર્મેટ**: 
   - મુખ્ય heading # પ્રકરણ
   - દરેક section ## 
   - દરેક ઉદાહરણ/પ્રશ્ન ### 
   - ઉકેલના પગલાં **પગલું 1:**, **પગલું 2:** વગેરે
9. **કોઈ introduction કે conclusion ન લખો**. સીધું content થી શરૂ કરો.
10. **Markdown code fences (```markdown```) ન વાપરો.**

"""

    if answer_content:
        prompt += f"""
📗 **જવાબો (Answer Key) - ચકાસણી માટે:**
નીચે પુસ્તકના અધિકૃત જવાબો છે. તમારા ઉકેલના છેલ્લા જવાબ આ સાથે મેળ ખાતા હોવા જોઈએ:

{answer_content}

"""

    prompt += f"""
📖 **પુસ્તકનું લખાણ (OCR Content):**

{section_content}

---

ઉપર આપેલા લખાણના બધા ઉદાહરણો અને સ્વાધ્યાયના પ્રશ્નોના વિગતવાર ઉકેલ હવે લખો. દરેક પ્રશ્ન માટે ખ્યાલ, પગલે-પગલે ઉકેલ, અને ટિપ્સ આપો.
"""
    return prompt


def call_deepseek(api_key, prompt):
    """Call DeepSeek API as a fallback. Returns response text or None."""
    if not api_key:
        return None
    url = "https://api.deepseek.com/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.3,
        "max_tokens": 8000
    }
    try:
        print("\n    [Calling DeepSeek Fallback]...", end="", flush=True)
        response = requests.post(url, json=data, headers=headers, timeout=180)
        if response.status_code == 200:
            res_json = response.json()
            text = res_json['choices'][0]['message']['content'].strip()
            if text:
                return text
        else:
            print(f" DeepSeek API error: {response.status_code} - {response.text}")
    except Exception as e:
        print(f" DeepSeek Connection error: {e}")
    return None


def call_gemini(api_keys, prompt, attempt_tracker):
    """Call Gemini API with key rotation. Returns response text or None."""
    max_attempts = len(api_keys)
    attempt = 0
    base_delay = 5.0
    
    while attempt < max_attempts:
        key_idx = attempt % len(api_keys)
        genai.configure(api_key=api_keys[key_idx])
        model = genai.GenerativeModel(MODEL_NAME)
        key_label = key_idx + 1
        
        try:
            response = model.generate_content(
                prompt,
                generation_config=genai.GenerationConfig(
                    max_output_tokens=65536,
                    temperature=0.3,  # Lower temp for more accurate math
                ),
                request_options={"timeout": 120}
            )
            
            # Check for blocks
            if response.candidates and len(response.candidates) > 0:
                finish_reason = response.candidates[0].finish_reason
                if finish_reason == 4 or "recitation" in str(finish_reason).lower():
                    print(f"\n    [Recitation Blocked Key {key_label}]")
                    attempt += 1
                    continue
            
            text = response.text.strip()
            if text:
                attempt_tracker["total_calls"] += 1
                return text
            else:
                print(f"\n    [Empty Response Key {key_label}]")
                attempt += 1
                time.sleep(1.0)
                
        except Exception as e:
            err_str = str(e)
            if "429" in err_str or "ResourceExhausted" in err_str or "quota" in err_str.lower():
                attempt += 1
                if len(api_keys) > 1:
                    next_key = (attempt % len(api_keys)) + 1
                    print(f"\n    [Key {key_label} Rate Limited] -> Key {next_key}", end="", flush=True)
                    time.sleep(0.5)
                else:
                    sleep_time = base_delay
                    match = re.search(r"Please retry in (\d+\.?\d*)s", err_str)
                    if match:
                        sleep_time = float(match.group(1)) + 1.0
                    print(f"\n    [Rate Limited] Sleeping {sleep_time:.0f}s...", end="", flush=True)
                    time.sleep(sleep_time)
                    base_delay = min(base_delay * 1.5, 60.0)
            else:
                print(f"\n    [API Error: {e}]")
                attempt += 1
                time.sleep(2.0)
    
    # Gemini failed, try DeepSeek fallback
    deepseek_key = get_deepseek_api_key()
    if deepseek_key:
        print("\n    [Gemini Failed. Falling back to DeepSeek]...", end="", flush=True)
        res = call_deepseek(deepseek_key, prompt)
        if res:
            attempt_tracker["total_calls"] += 1
            return res
            
    return None


# ── Main ───────────────────────────────────────────────────────────────

def main():
    api_keys = get_api_keys()
    if not api_keys:
        print("Error: No API keys found in .env file.")
        sys.exit(1)

    # Parse args
    delay = FREE_TIER_DELAY
    if "--paid" in sys.argv:
        delay = PAID_TIER_DELAY
        sys.argv.remove("--paid")

    # Determine which chapters to process
    start_ch = 0
    end_ch = len(CHAPTERS) - 1
    
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) >= 1:
        # Find chapter by ID
        target = args[0]
        for i, ch in enumerate(CHAPTERS):
            if ch["id"] == target or ch["id"] == target.zfill(2):
                start_ch = i
                end_ch = i
                break
    if len(args) >= 2:
        target2 = args[1]
        for i, ch in enumerate(CHAPTERS):
            if ch["id"] == target2 or ch["id"] == target2.zfill(2):
                end_ch = i
                break

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    chapters_to_process = CHAPTERS[start_ch:end_ch + 1]

    print("=" * 65)
    print("   GUJARATI MATH TEACHING CONTENT GENERATOR")
    print("=" * 65)
    print(f"API Keys:  {len(api_keys)}")
    print(f"Model:     {MODEL_NAME}")
    print(f"Chapters:  {len(chapters_to_process)} ({chapters_to_process[0]['id']} to {chapters_to_process[-1]['id']})")
    print(f"Output:    {OUTPUT_DIR}/")
    print(f"Delay:     {delay}s between requests")
    print("=" * 65)
    print()

    tracker = {"total_calls": 0}
    total_sections = sum(len(ch["sections"]) for ch in chapters_to_process)
    section_idx = 0
    start_time = time.time()

    for chapter in chapters_to_process:
        ch_id = chapter["id"]
        ch_name = chapter["name"]
        output_file = os.path.join(OUTPUT_DIR, f"chapter_{ch_id}.md")

        # Check if already processed
        if os.path.exists(output_file) and os.path.getsize(output_file) > 500:
            section_count = len(chapter["sections"])
            print(f"પ્રકરણ {ch_id}: {ch_name} [Skipped - already exists]")
            section_idx += section_count
            continue

        print(f"\n{'─' * 65}")
        print(f"પ્રકરણ {ch_id}: {ch_name} ({chapter['name_en']})")
        print(f"{'─' * 65}")

        # Collect answer key content
        answer_content = collect_answer_content(chapter["answer_pages"], ch_id)

        # Process each section and concatenate results
        chapter_output_parts = []
        chapter_output_parts.append(f"# પ્રકરણ {ch_id}: {ch_name}\n\n")

        for section in chapter["sections"]:
            section_idx += 1
            sec_id = section["id"]
            
            print(f"  Section {sec_id} [{section_idx}/{total_sections}]: ", end="", flush=True)

            # Collect OCR content for this section
            section_content = collect_section_content(section)
            
            if not section_content.strip():
                print("No OCR pages found, skipping.")
                continue

            # Count pages
            page_count = sum(1 for p in section["pages"] if read_ocr_page(p))
            print(f"({page_count} pages) Processing...", end="", flush=True)

            # Build prompt
            # For individual sections, use a focused prompt
            section_chapter = chapter.copy()
            prompt = build_teaching_prompt(section_chapter, section_content, answer_content)

            # Call API
            result = call_gemini(api_keys, prompt, tracker)

            if result:
                chapter_output_parts.append(f"\n\n## વિભાગ {sec_id}\n\n")
                chapter_output_parts.append(result)
                print(f" Done! ({len(result)} chars)")
            else:
                print(" FAILED!")
                chapter_output_parts.append(f"\n\n## વિભાગ {sec_id}\n\n*[Generation failed for this section]*\n")

            # Throttle
            time.sleep(delay)

        # Write chapter file
        full_chapter = "".join(chapter_output_parts)
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(full_chapter)
        
        print(f"\n  ✓ Saved: {output_file} ({len(full_chapter):,} chars)")

    elapsed = time.time() - start_time
    
    print(f"\n{'=' * 65}")
    print("                   GENERATION COMPLETE")
    print(f"{'=' * 65}")
    print(f"Total API calls:    {tracker['total_calls']}")
    print(f"Total time:         {elapsed:.0f}s ({elapsed/60:.1f} min)")
    print(f"Output directory:   {OUTPUT_DIR}/")
    print(f"{'=' * 65}")


if __name__ == "__main__":
    main()
