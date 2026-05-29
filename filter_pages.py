"""
filter_pages.py - Fast Local Pre-scan for Target Pages
=======================================================

Scans all pages of the PDF using fast local Tesseract OCR (low-res)
to identify pages containing:
  - 'સ્વાધ્યાય' (Exercise / Swadhyay)
  - 'ઉદાહરણ' (Example / Udaharan)

Outputs a JSON file (target_pages.json) with the list of matching
page numbers for the batch OCR engine to consume.
"""

import os
import sys
import io
import json
import time
import fitz  # PyMuPDF
from PIL import Image
import pytesseract

# Fix Windows console encoding for Gujarati text
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# Configure Tesseract
TESSERACT_EXE = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
if os.path.exists(TESSERACT_EXE):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_EXE

DEFAULT_PDF = "Std-10_Maths_GujaratiMedium.pdf"
OUTPUT_FILE = "target_pages.json"

# Keywords to search for (Gujarati)
KEYWORDS = [
    "સ્વાધ્યાય",   # Exercise
    "ઉદાહરણ",      # Example
]

# Also search for common OCR variants / partial matches
# Tesseract sometimes misreads characters, so we add fuzzy variants
KEYWORD_VARIANTS = [
    "સ્વાધ્યાય",
    "સ્વાધ્યયા",
    "સ્વાધ્યા",
    "ઉદાહરણ",
    "ઉદાહરણે",
    "ઉદાહર",
]


def get_tesseract_config():
    """Generates Tesseract config utilizing local tessdata directory."""
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    local_tessdata = os.path.join(workspace_dir, "tessdata")
    if os.path.exists(local_tessdata):
        tessdata_arg = local_tessdata.replace("\\", "/")
        return f'--tessdata-dir {tessdata_arg}'
    return ""


def scan_page(doc, page_idx, tess_config):
    """Render a single page at low DPI and run Tesseract OCR. Returns extracted text."""
    page = doc[page_idx]
    # Use low DPI (100) for speed - we just need to detect keywords, not full quality
    pix = page.get_pixmap(dpi=100)
    img_bytes = pix.tobytes("png")
    img = Image.open(io.BytesIO(img_bytes))
    
    try:
        text = pytesseract.image_to_string(img, lang="guj+eng", config=tess_config)
        return text
    except Exception as e:
        print(f"  [Tesseract Error on page {page_idx + 1}]: {e}")
        return ""


def check_keywords(text):
    """Check if the text contains any of the target keywords. Returns list of matched keywords."""
    text_lower = text.lower()
    matches = []
    for keyword in KEYWORD_VARIANTS:
        if keyword in text or keyword.lower() in text_lower:
            # Map variants back to canonical form
            if "સ્વાધ્યાય" in keyword or "સ્વાધ્યયા" in keyword or "સ્વાધ્યા" in keyword:
                canonical = "સ્વાધ્યાય"
            else:
                canonical = "ઉદાહરણ"
            if canonical not in matches:
                matches.append(canonical)
    return matches


def main():
    if not os.path.exists(DEFAULT_PDF):
        print(f"Error: PDF file '{DEFAULT_PDF}' not found.")
        sys.exit(1)

    doc = fitz.open(DEFAULT_PDF)
    total_pages = len(doc)
    tess_config = get_tesseract_config()

    print("=" * 60)
    print("        FAST LOCAL PAGE FILTER (Tesseract Pre-scan)")
    print("=" * 60)
    print(f"PDF: {DEFAULT_PDF} ({total_pages} pages)")
    print(f"Keywords: {', '.join(KEYWORDS)}")
    print(f"Output: {OUTPUT_FILE}")
    print("=" * 60)
    print()

    target_pages = []          # List of {page, keywords} dicts
    swadhyay_pages = []        # Pages with exercise content
    udaharan_pages = []        # Pages with example content

    start_time = time.time()

    for page_idx in range(total_pages):
        page_num = page_idx + 1
        progress = f"[{page_num:3d}/{total_pages}]"
        
        print(f"{progress} Scanning page {page_num}...", end="", flush=True)
        
        text = scan_page(doc, page_idx, tess_config)
        matches = check_keywords(text)
        
        if matches:
            target_pages.append({
                "page": page_num,
                "keywords": matches
            })
            if "સ્વાધ્યાય" in matches:
                swadhyay_pages.append(page_num)
            if "ઉદાહરણ" in matches:
                udaharan_pages.append(page_num)
            print(f" ✓ MATCH: {', '.join(matches)}")
        else:
            print(f" -")

    elapsed = time.time() - start_time

    # Save results
    result = {
        "pdf": DEFAULT_PDF,
        "total_pages": total_pages,
        "scan_time_seconds": round(elapsed, 1),
        "target_page_count": len(target_pages),
        "swadhyay_pages": swadhyay_pages,
        "udaharan_pages": udaharan_pages,
        "all_target_pages": sorted(set(
            entry["page"] for entry in target_pages
        )),
        "details": target_pages
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    # Print summary
    print()
    print("=" * 60)
    print("                    SCAN SUMMARY")
    print("=" * 60)
    print(f"Total pages scanned:  {total_pages}")
    print(f"Total matches found:  {len(target_pages)}")
    print(f"  સ્વાધ્યાય pages:     {len(swadhyay_pages)} → {swadhyay_pages}")
    print(f"  ઉદાહરણ pages:       {len(udaharan_pages)} → {udaharan_pages}")
    print(f"Unique target pages:  {len(result['all_target_pages'])}")
    print(f"Scan time:            {elapsed:.1f}s ({elapsed/total_pages:.2f}s/page)")
    print(f"API calls saved:      {total_pages - len(result['all_target_pages'])} pages skipped!")
    print(f"Results saved to:     {OUTPUT_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    main()
