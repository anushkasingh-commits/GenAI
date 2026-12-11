# load.py
# Purpose: Step 1 - Load & Extract. Turn each page of an image PDF into text using OCR.
# Change PDF_PATH to your image-based PDF. Run this file from the project folder.

from pdf2image import convert_from_path
import pytesseract

PDF_PATH = "samplePDF/RAG_Pipeline_Guide.pdf"


def load_pdf(path):
    # Each page becomes an image
    images = convert_from_path(path, dpi=300)
    pages = []
    for page_number, image in enumerate(images, start=1):
        text = pytesseract.image_to_string(image)
        pages.append({"page": page_number, "text": text})
    return pages


if __name__ == "__main__":
    pages = load_pdf(PDF_PATH)
    print("STEP 1 - LOAD & EXTRACT (OCR)")
    print("Pages loaded:", len(pages))
    print("First 300 characters of page 1:")
    print(pages[0]["text"][:300])