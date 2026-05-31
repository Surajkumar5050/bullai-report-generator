import os
import json
from extractor import parse_document, extract_financial_data
from chart_generator import generate_all_charts
from report_generator import generate_report_pdf

pdf_path = r"C:\Users\Suraj Kumar Sahoo\Downloads\ICICI Q2FY26.pdf"
company_name = "ICICI Bank"

print(f"Loading {pdf_path}...")
with open(pdf_path, "rb") as f:
    file_bytes = f.read()

print("Parsing document...")
text = parse_document(file_bytes, os.path.basename(pdf_path))
print(f"Extracted raw text size: {len(text)} chars")

print("Extracting financial data...")
data = extract_financial_data(text, company_name)

# Print keys and some of the data to verify
print("--- Extracted Data Keys ---")
print(list(data.keys()))

print("\n--- Summary ---")
print(json.dumps(data.get("summary"), indent=2))

print("\n--- P&L ---")
print(json.dumps(data.get("pnl"), indent=2))

print("\n--- Balance Sheet ---")
print(json.dumps(data.get("balance_sheet"), indent=2))

print("\n--- Cashflow ---")
print(json.dumps(data.get("cashflow"), indent=2))

print("\n--- Ratios ---")
print(json.dumps(data.get("ratios"), indent=2))

print("\n--- Quarterly ---")
print(json.dumps(data.get("quarterly"), indent=2))

print("\n--- Shareholding ---")
print(json.dumps(data.get("shareholding"), indent=2))

print("\n--- Price Performance ---")
print(json.dumps(data.get("price_perf"), indent=2))

print("\n--- rev_trend ---")
print(json.dumps(data.get("rev_trend"), indent=2))

print("\n--- ebitda_trend ---")
print(json.dumps(data.get("ebitda_trend"), indent=2))

print("\n--- pat_trend ---")
print(json.dumps(data.get("pat_trend"), indent=2))

print("\n--- seg_trend ---")
print(json.dumps(data.get("seg_trend"), indent=2))

print("\nGenerating charts...")
charts = generate_all_charts(data)

print("Generating PDF...")
pdf_bytes = generate_report_pdf(data, charts)

out_pdf = "test_run_output.pdf"
with open(out_pdf, "wb") as f:
    f.write(pdf_bytes)

print(f"PDF generated: {out_pdf} (size: {len(pdf_bytes)} bytes)")
