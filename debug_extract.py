import sys
import io
from pypdf import PdfReader

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

pdf_path = r"C:\Users\Suraj Kumar Sahoo\Downloads\Eternal-Geojit.pdf"
reader = PdfReader(pdf_path)
print(f"Total pages: {len(reader.pages)}")

# Print page 1
print("=== PAGE 1 ===")
print(reader.pages[0].extract_text()[:2000])





