import os
import sys
import io
import fitz  # PyMuPDF
from PIL import Image
import google.generativeai as genai

def get_gemini_api_key():
    """Reads the Gemini API key from the local .env file."""
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                if "Germini_api" in line:
                    parts = line.split("=")
                    if len(parts) >= 2:
                        key = parts[1].strip().strip('"').strip("'")
                        return key
    return None

def process_page_gemini(pdf_path, page_num, output_md_path):
    """Renders a PDF page and sends it directly to Gemini API for multimodal OCR."""
    api_key = get_gemini_api_key()
    if not api_key:
        print("Error: Gemini API key not found in .env file (expected 'Germini_api=...').")
        return

    # Check key format warning (Gemini keys start with AIzaSy)
    if not api_key.startswith("AIzaSy"):
        print("Warning: Your Germini_api key in .env does not appear to be a standard Google Gemini API key.")
        print("Standard Gemini keys usually start with 'AIzaSy'. Please verify it at https://aistudio.google.com/\n")

    print(f"Configuring Gemini API key...")
    genai.configure(api_key=api_key)
    
    # We use 'models/gemini-2.5-flash' (which supports vision and is highly efficient)
    model_name = "models/gemini-2.5-flash"
    print(f"Using Model: {model_name}")

    print(f"1. Loading page {page_num} from '{pdf_path}'...")
    doc = fitz.open(pdf_path)
    if page_num < 1 or page_num > len(doc):
        print(f"Error: Page number must be between 1 and {len(doc)}.")
        return

    # Render page to image in-memory at 150 DPI for good OCR quality
    page = doc[page_num - 1]
    pix = page.get_pixmap(dpi=150)
    img_bytes = pix.tobytes("png")
    img = Image.open(io.BytesIO(img_bytes))

    prompt = """
This is an image of a page from a Standard 10 Gujarati Medium Mathematics textbook.
Perform OCR on this image. 

Instructions:
1. Extract all Gujarati and English text exactly as written.
2. For all mathematical formulas, fractions, square roots, and equations, output them in clean LaTeX inline syntax \\( ... \\) or block syntax \\[ ... \\].
3. Ensure no text is lost, and preserve the original layout (headers, bullet points, numbered lists).
4. Output ONLY the extracted markdown content. Do not write any greetings, conversational remarks, or markdown code fence blocks (like ```markdown).
"""

    print("2. Sending image directly to Gemini API...")
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content([prompt, img])
        
        cleaned_markdown = response.text.strip()
        
        if cleaned_markdown:
            with open(output_md_path, "w", encoding="utf-8") as f:
                f.write(cleaned_markdown)
            print(f"Success! Direct OCR written to: {output_md_path}")
            
            # Safe print first few lines of output
            print("\nPreview of Output:")
            lines = cleaned_markdown.split("\n")
            preview = "\n".join(lines[:10])
            safe_preview = preview.encode(sys.stdout.encoding or 'utf-8', errors='replace').decode(sys.stdout.encoding or 'utf-8')
            print(safe_preview)
        else:
            print("Received empty response from Gemini API.")
            
    except Exception as e:
        print(f"Gemini API call failed: {e}")

if __name__ == "__main__":
    pdf_file = "Std-10_Maths_GujaratiMedium.pdf"
    
    # Process page 19 by default for testing
    page = 19
    output_md = "page_19_cleaned_gemini.md"
    
    if len(sys.argv) >= 2:
        try:
            page = int(sys.argv[1])
            output_md = f"page_{page}_cleaned_gemini.md"
        except ValueError:
            print("Usage: python ocr_math_gemini.py [page_number]")
            sys.exit(1)
            
    process_page_gemini(pdf_file, page, output_md)
