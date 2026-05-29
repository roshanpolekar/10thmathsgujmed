import os
import sys
import io
import time
import re
import fitz  # PyMuPDF
from PIL import Image
import google.generativeai as genai
import pytesseract

# Configure path to the Tesseract executable
TESSERACT_EXE = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(TESSERACT_EXE):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_EXE


# Configuration constants
MODEL_NAME = "models/gemini-2.5-flash"
DEFAULT_PDF = "Std-10_Maths_GujaratiMedium.pdf"
OUTPUT_DIR = "ocr_output"
CONSOLIDATED_FILE = "Std-10_Maths_OCR_Complete.md"
FREE_TIER_DELAY = 4.5  # 4.5s delay = ~13 requests per minute (safely under 15 RPM)

def get_gemini_api_keys():
    """Reads ALL Gemini API keys from the local .env file (supports key rotation)."""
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

def get_tesseract_config():
    """Generates Tesseract config utilizing local tessdata directory."""
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    local_tessdata = os.path.join(workspace_dir, "tessdata")
    if os.path.exists(local_tessdata):
        tessdata_arg = local_tessdata.replace("\\", "/")
        return f'--tessdata-dir {tessdata_arg}'
    return ""

def ocr_single_page(api_keys, img, page_num):
    """Sends image to Gemini API with math-ocr prompts. Rotates between API keys on rate limits."""
    prompt = """
You are a high-fidelity OCR system. Transcribe all text, numbers, and math expressions from the provided image.
The image contains mathematical text in Gujarati.
Follow these guidelines carefully:
1. Transcribe the Gujarati and English text verbatim. Preserve layout, headings, and paragraph structure.
2. Format all mathematical equations, formulas, fractions, square roots, and variables in LaTeX syntax: use inline \\( ... \\) for inline math and \\[ ... \\] for display equations.
3. Do not include any introductory or concluding comments. Output ONLY the transcribed content. Do not use markdown code fence blocks like ```markdown.
"""

    has_recitation_block = False
    max_attempts = 5 * len(api_keys)  # More attempts with multiple keys
    attempt = 0
    base_delay = 5.0
    
    while attempt < max_attempts:
        # Rotate through API keys
        key_idx = attempt % len(api_keys)
        genai.configure(api_key=api_keys[key_idx])
        model = genai.GenerativeModel(MODEL_NAME)
        key_label = key_idx + 1
        
        try:
            response = model.generate_content([prompt, img])
            
            # Check for recitation block
            is_blocked = False
            if response.candidates and len(response.candidates) > 0:
                finish_reason = response.candidates[0].finish_reason
                if finish_reason == 4 or "recitation" in str(finish_reason).lower():
                    is_blocked = True
            
            if is_blocked:
                print(f"\n  [Recitation Blocked on Key {key_label}] (Attempt {attempt+1}/{max_attempts})")
                has_recitation_block = True
                break  # Recitation won't be fixed by key rotation
            
            text = response.text.strip()
            if text:
                return text
            else:
                print(f"\n  [Empty Response Key {key_label}] (Attempt {attempt+1}/{max_attempts})")
                attempt += 1
                time.sleep(1.0)
                
        except Exception as e:
            err_str = str(e)
            if "429" in err_str or "ResourceExhausted" in err_str or "quota" in err_str.lower():
                attempt += 1
                # If we have another key available, switch immediately with minimal delay
                if len(api_keys) > 1:
                    next_key = (attempt % len(api_keys)) + 1
                    print(f"\n  [Key {key_label} Rate Limited] Switching to Key {next_key}... (Attempt {attempt}/{max_attempts})")
                    time.sleep(0.5)  # Tiny delay before trying next key
                else:
                    # Single key: parse and wait
                    sleep_time = base_delay
                    match = re.search(r"Please retry in (\d+\.?\d*)s", err_str)
                    if match:
                        sleep_time = float(match.group(1)) + 1.0
                    else:
                        match2 = re.search(r"seconds:\s*(\d+)", err_str)
                        if match2:
                            sleep_time = float(match2.group(1)) + 1.0
                    print(f"\n  [Rate Limited: 429] Sleeping {sleep_time:.1f}s (Attempt {attempt}/{max_attempts})...")
                    time.sleep(sleep_time)
                    base_delay = min(base_delay * 1.5, 60.0)
            else:
                print(f"\n  [API Error Key {key_label}: {e}] (Attempt {attempt+1}/{max_attempts})")
                attempt += 1
                time.sleep(2.0)
                    
    # Fallback to local Tesseract OCR only if blocked by recitation
    if has_recitation_block:
        print(f"\n  [Recitation Blocked] Falling back to Tesseract for page {page_num}...")
        try:
            tess_config = get_tesseract_config()
            if os.path.exists(TESSERACT_EXE):
                text_tess = pytesseract.image_to_string(img, lang="guj+eng", config=tess_config)
                if text_tess.strip():
                    fallback_header = f"<!-- [Tesseract OCR Fallback - Gemini Blocked on page {page_num}] -->\n\n"
                    return fallback_header + text_tess.strip()
        except Exception as te:
            print(f"  Tesseract fallback failed: {te}")
    else:
        print(f"\n  [All Keys Exhausted] Page {page_num} failed after {max_attempts} attempts.")
        

    return None

def compile_consolidated_markdown(start_page, end_page):
    """Combines individual page markdown files into a single consolidated file."""
    print(f"\nCompiling pages {start_page} to {end_page} into '{CONSOLIDATED_FILE}'...")
    
    # Use utf-8-sig to write BOM so Windows text editors (Notepad) handle Unicode correctly
    with open(CONSOLIDATED_FILE, "w", encoding="utf-8-sig") as out_f:
        out_f.write(f"# Standard 10 Mathematics Textbook OCR\n")
        out_f.write(f"Generated via Gemini 2.5 Flash API on {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        for page_num in range(start_page, end_page + 1):
            page_file = os.path.join(OUTPUT_DIR, f"page_{page_num}.md")
            if os.path.exists(page_file):
                with open(page_file, "r", encoding="utf-8") as pf:
                    content = pf.read()
                out_f.write(f"\n\n---\n## Page {page_num}\n---\n\n")
                out_f.write(content)
                out_f.write("\n")
            else:
                out_f.write(f"\n\n---\n## Page {page_num} (Missing/Not Processed)\n---\n\n")
                
    print("Consolidated Markdown file written successfully.")

def main():
    import json as _json
    
    api_keys = get_gemini_api_keys()
    if not api_keys:
        print("Error: No Gemini API keys found in .env file (expected 'Germini_api=...').")
        sys.exit(1)

    print(f"Found {len(api_keys)} API key(s)")
    for i, key in enumerate(api_keys):
        prefix = key[:10] + "..." if len(key) > 10 else key
        valid = key.startswith("AIzaSy")
        status = "OK" if valid else "WARNING: non-standard prefix"
        print(f"  Key {i+1}: {prefix} ({status})")
    print()
    # Keys will be passed directly to ocr_single_page for rotation
    # genai.configure is called per-request to switch keys

    # Open PDF
    if not os.path.exists(DEFAULT_PDF):
        print(f"Error: PDF file '{DEFAULT_PDF}' not found in the workspace.")
        sys.exit(1)

    doc = fitz.open(DEFAULT_PDF)
    total_pages = len(doc)

    # Check for paid tier flag
    delay = FREE_TIER_DELAY
    if "--paid" in sys.argv:
        delay = 0.1
        sys.argv.remove("--paid")

    # Check for --filter mode (reads target_pages.json)
    use_filter = False
    filter_file = "target_pages.json"
    if "--filter" in sys.argv:
        use_filter = True
        sys.argv.remove("--filter")

    if use_filter:
        # Read filtered page list from pre-scan
        if not os.path.exists(filter_file):
            print(f"Error: Filter file '{filter_file}' not found. Run filter_pages.py first.")
            sys.exit(1)
        
        with open(filter_file, "r", encoding="utf-8") as ff:
            filter_data = _json.load(ff)
        
        pages_to_process = sorted(filter_data.get("all_target_pages", []))
        
        if not pages_to_process:
            print("No target pages found in filter file. Nothing to process.")
            sys.exit(0)
        
        print("==================================================")
        print("     GEMINI BATCH PDF OCR ENGINE (FILTERED)")
        print("==================================================")
        print(f"Input PDF: {DEFAULT_PDF}")
        print(f"Total Pages in PDF: {total_pages}")
        print(f"Filtered Target Pages: {len(pages_to_process)}")
        print(f"Pages: {pages_to_process}")
        print(f"Output Directory: {OUTPUT_DIR}/")
        print(f"Using Model: {MODEL_NAME}")
        print(f"Throttling Delay: {delay}s between requests")
        print(f"API calls saved: {total_pages - len(pages_to_process)} pages skipped!")
        print("==================================================\n")
    else:
        # Parse command line page range arguments
        start_page = 1
        end_page = total_pages

        if len(sys.argv) >= 2:
            try:
                start_page = int(sys.argv[1])
                if len(sys.argv) >= 3:
                    end_page = int(sys.argv[2])
                else:
                    end_page = start_page
            except ValueError:
                print("Usage: python batch_ocr_gemini.py [start_page] [end_page] [--paid] [--filter]")
                sys.exit(1)

        start_page = max(1, min(start_page, total_pages))
        end_page = max(start_page, min(end_page, total_pages))
        pages_to_process = list(range(start_page, end_page + 1))

        print("==================================================")
        print("           GEMINI BATCH PDF OCR ENGINE")
        print("==================================================")
        print(f"Input PDF: {DEFAULT_PDF}")
        print(f"Total Pages: {total_pages}")
        print(f"Target Range: Pages {start_page} to {end_page} ({end_page - start_page + 1} pages)")
        print(f"Output Directory: {OUTPUT_DIR}/")
        print(f"Using Model: {MODEL_NAME}")
        print(f"Throttling Delay: {delay}s between requests")
        print("==================================================\n")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    success_count = 0
    skip_count = 0
    fail_count = 0

    for i, page_num in enumerate(pages_to_process):
        page_file = os.path.join(OUTPUT_DIR, f"page_{page_num}.md")
        idx = page_num - 1

        # 1. Skip if already exists (Resume logic)
        if os.path.exists(page_file) and os.path.getsize(page_file) > 10:
            print(f"Page {page_num} [{i+1}/{len(pages_to_process)}]: [Skipped] (Already processed: {page_file})")
            skip_count += 1
            continue

        # 1b. Direct Tesseract for known administrative pages (4-8) to avoid copyright recitation blocks
        if page_num in [4, 5, 6, 7, 8]:
            print(f"Page {page_num} [{i+1}/{len(pages_to_process)}]: Processing administrative page (Direct Tesseract Fallback)...", end="", flush=True)
            try:
                page = doc[idx]
                pix = page.get_pixmap(dpi=150)
                img_bytes = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_bytes))
                tess_config = get_tesseract_config()
                
                text_tess = pytesseract.image_to_string(img, lang="guj+eng", config=tess_config)
                if text_tess.strip():
                    fallback_header = f"<!-- [Tesseract OCR - Administrative Page {page_num}] -->\n\n"
                    with open(page_file, "w", encoding="utf-8") as f:
                        f.write(fallback_header + text_tess.strip())
                    print(" Done (Tesseract)!")
                    success_count += 1
                else:
                    print(" Failed (Tesseract returned empty)")
                    fail_count += 1
            except Exception as e:
                print(f" Failed (Tesseract Error: {e})")
                fail_count += 1
            continue

        print(f"Page {page_num} [{i+1}/{len(pages_to_process)}]: Processing...", end="", flush=True)

        try:
            # 2. Render PDF page to in-memory PIL image
            page = doc[idx]
            pix = page.get_pixmap(dpi=150)
            img_bytes = pix.tobytes("png")
            img = Image.open(io.BytesIO(img_bytes))

            # 3. Call API (rotates between keys on rate limits)
            text = ocr_single_page(api_keys, img, page_num)
            
            if text:
                # 4. Save individual file immediately
                with open(page_file, "w", encoding="utf-8") as f:
                    f.write(text)
                print(" Done!")
                success_count += 1
            else:
                print(" Failed (empty response)")
                fail_count += 1

            # 5. Throttle request rate
            if i < len(pages_to_process) - 1:
                time.sleep(delay)

        except Exception as e:
            print(f" Failed!")
            print(f"  Error on page {page_num}: {e}")
            fail_count += 1
            if i < len(pages_to_process) - 1:
                time.sleep(delay)

    # Compile all processed pages to the consolidated output file
    if pages_to_process:
        compile_consolidated_markdown(min(pages_to_process), max(pages_to_process))

    print("\n==================================================")
    print("                RUN SUMMARY")
    print("==================================================")
    print(f"Successful: {success_count}")
    print(f"Skipped (Resumed): {skip_count}")
    print(f"Failed: {fail_count}")
    print(f"Total in target list: {len(pages_to_process)}")
    print("==================================================\n")

if __name__ == "__main__":
    main()
