import os
import traceback
from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import Response, FileResponse
import uvicorn

from extractor import parse_document, extract_financial_data
from chart_generator import generate_all_charts
from report_generator import generate_report_pdf

app = FastAPI(title="Bull AI — Financial Report Generator")

os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def root():
    return FileResponse("static/index.html")


@app.post("/generate")
async def generate_report(
    company_name: str = Form(...),
    file: UploadFile = File(...),
):
    try:
        file_bytes = await file.read()
        filename   = file.filename or "document.pdf"

        if not file_bytes:
            raise HTTPException(status_code=400, detail="Uploaded file is empty.")

        text = parse_document(file_bytes, filename)
        if not text or len(text.strip()) < 50:
            raise HTTPException(status_code=400, detail="Could not extract text from the document.")

        data      = extract_financial_data(text, company_name)
        charts    = generate_all_charts(data)
        pdf_bytes = generate_report_pdf(data, charts)

        safe    = "".join(c if c.isalnum() or c in "-_ " else "" for c in company_name).strip().replace(" ", "_")
        dl_name = f"{safe}_Research_Report.pdf"

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{dl_name}"'},
        )

    except HTTPException:
        raise
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
