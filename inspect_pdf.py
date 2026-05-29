import fitz  # PyMuPDF

def inspect_pdf(pdf_path):
    print(f"Opening '{pdf_path}'...")
    try:
        doc = fitz.open(pdf_path)
    except Exception as e:
        print(f"Error opening PDF: {e}")
        return

    print("\n--- PDF Information ---")
    print(f"Total Pages: {len(doc)}")
    
    # Print metadata
    print("\nMetadata:")
    for key, value in doc.metadata.items():
        if value:
            print(f"  {key}: {value}")

    # Check for selectable text on the first few pages
    print("\n--- Content Check (First 3 Pages) ---")
    for page_num in range(min(3, len(doc))):
        page = doc[page_num]
        text = page.get_text().strip()
        print(f"\nPage {page_num + 1}:")
        if text:
            # Show first 150 characters
            preview = text[:150].replace('\n', ' ')
            print(f"  [Selectable Text Found] Preview: {preview}...")
        else:
            print("  [No Selectable Text Found] (Could be a scanned image page or blank page)")

if __name__ == "__main__":
    inspect_pdf("Std-10_Maths_GujaratiMedium.pdf")
