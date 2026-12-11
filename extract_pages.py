
import pymupdf
import os

# Open the original question PDF
pdf = pymupdf.open("actual_pdf2.pdf")

# Create a folder to store page images
os.makedirs("rendered_pages", exist_ok=True)

# Pages containing diagram-dependent questions
pages_to_extract = [3, 4, 5, 6, 7, 8, 10, 11, 12]

for page_number in pages_to_extract:

    # PDF pages are indexed from 0
    page = pdf[page_number - 1]

    # Render page at 2x resolution
    pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2))

    # Save the image
    output_path = f"rendered_pages/page_{page_number}.png"
    pix.save(output_path)

    print("Saved:", output_path)

pdf.close()

print("\nAll selected pages extracted successfully!")
