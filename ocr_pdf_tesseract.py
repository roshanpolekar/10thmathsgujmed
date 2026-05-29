import os
import sys
import io
import fitz  # PyMuPDF
from PIL import Image
import pytesseract

# Configure path to the Tesseract executable
TESSERACT_EXE = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
pytesseract.pytesseract.tesseract_cmd = TESSERACT_EXE

def ocr_pdf_tesseract(pdf_path, output_txt_path, start_page=1, end_page=None, verbose=True):
    """
    Runs Tesseract OCR on a specified page range of a PDF and writes output to a text file.
    
    Parameters:
      pdf_path: Path to the input PDF file.
      output_txt_path: Path to write the OCR text output.
      start_page: 1-indexed start page.
      end_page: 1-indexed end page (inclusive). If None, processes to the end of the PDF.
      verbose: Whether to print progress information.
    """
    if not os.path.exists(pdf_path):
        print(f"Error: PDF file '{pdf_path}' not found.")
        return

    if not os.path.exists(TESSERACT_EXE):
        print(f"Error: Tesseract OCR executable not found at '{TESSERACT_EXE}'.")
        print("Please verify the installation.")
        return

    # Set up custom local tessdata directory
    workspace_dir = os.path.dirname(os.path.abspath(__file__))
    local_tessdata = os.path.join(workspace_dir, "tessdata")
    
    if not os.path.exists(local_tessdata):
        print(f"Error: Local tessdata directory '{local_tessdata}' not found.")
        print("Please ensure the Gujarati trained data is downloaded.")
        return

    # Tesseract configuration to use our local tessdata directory
    # We escape backslashes for the command-line argument
    tessdata_arg = local_tessdata.replace("\\", "/")
    tess_config = f'--tessdata-dir {tessdata_arg}'

    doc = fitz.open(pdf_path)
    total_pages = len(doc)
    
    if end_page is None or end_page > total_pages:
        end_page = total_pages
        
    start_page = max(1, start_page)
    end_page = min(total_pages, end_page)

    print(f"\nPDF opened successfully: {total_pages} total pages.")
    print(f"Target OCR Range: Pages {start_page} to {end_page} (inclusive).")
    print(f"Using Tesseract: {TESSERACT_EXE}")
    print(f"Tessdata config: {tess_config}\n")

    # Open/Create the output text file in append mode
    # Using UTF-8-sig to write a BOM so Windows text editors (like Notepad) open it as UTF-8
    with open(output_txt_path, "a", encoding="utf-8-sig") as out_file:
        for idx in range(start_page - 1, end_page):
            page_num = idx + 1
            print(f"Processing Page {page_num}/{end_page}...", end="", flush=True)
            
            try:
                # Render page to an in-memory image
                page = doc[idx]
                pix = page.get_pixmap(dpi=150) # 150 DPI is recommended for accurate and fast OCR
                img_bytes = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_bytes))
                
                # Run OCR with Gujarati + English languages
                page_text = pytesseract.image_to_string(img, lang="guj+eng", config=tess_config)
                
                # Write page text to file
                out_file.write(f"\n\n--- PAGE {page_num} ---\n\n")
                out_file.write(page_text)
                out_file.flush() # Force write to disk
                
                print(" Done!")
                if verbose and page_text.strip():
                    # Print preview of page content (first few lines)
                    lines = [line.strip() for line in page_text.split("\n") if line.strip()]
                    preview = " | ".join(lines[:3])
                    # Safely handle printing Unicode characters to Windows terminal console
                    try:
                        print(f"  Preview: {preview[:150]}...")
                    except UnicodeEncodeError:
                        safe_preview = preview[:150].encode(sys.stdout.encoding or 'utf-8', errors='replace').decode(sys.stdout.encoding or 'utf-8')
                        print(f"  Preview (encoded): {safe_preview}...")
                elif verbose:
                    print("  No text detected.")
            except Exception as e:
                print(f" Failed!")
                print(f"  Error on page {page_num}: {e}")
                
    print(f"\nOCR process completed! Output written to '{output_txt_path}'.")

if __name__ == "__main__":
    pdf_file = "Std-10_Maths_GujaratiMedium.pdf"
    output_file = "gujarati_math_text.txt"
    
    # Defaults to page 3 (first content page) by default for testing
    start = 3
    end = 3
    
    if len(sys.argv) >= 2:
        try:
            start = int(sys.argv[1])
            if len(sys.argv) >= 3:
                end = int(sys.argv[2])
            else:
                end = start
        except ValueError:
            print("Usage: python ocr_pdf_tesseract.py [start_page] [end_page]")
            sys.exit(1)
            
    print(f"Executing OCR test for page range {start} to {end}...")
    ocr_pdf_tesseract(pdf_file, output_file, start_page=start, end_page=end)
