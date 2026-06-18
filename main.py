import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()

from extractor import extract_text
from matcher import match

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB

app = FastAPI(title="CV Checker")

static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
async def index():
    return FileResponse(static_dir / "index.html")


@app.post("/match")
async def match_cvs(
    job_description: UploadFile = File(...),
    cvs: list[UploadFile] = File(...),
):
    if not job_description.filename.endswith(".docx"):
        raise HTTPException(status_code=400, detail="Opdracht moet een .docx bestand zijn.")

    for cv in cvs:
        if not cv.filename.endswith(".docx"):
            raise HTTPException(
                status_code=400,
                detail=f"CV '{cv.filename}' moet een .docx bestand zijn.",
            )

    jd_bytes = await job_description.read()
    if len(jd_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="Opdracht bestand is te groot (max 5 MB).")

    cv_list = []
    for cv in cvs:
        cv_bytes = await cv.read()
        if len(cv_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=400,
                detail=f"CV '{cv.filename}' is te groot (max 5 MB).",
            )
        cv_list.append((cv.filename, extract_text(cv_bytes)))

    if not cv_list:
        raise HTTPException(status_code=400, detail="Upload minimaal één CV.")

    jd_text = extract_text(jd_bytes)

    try:
        results = match(jd_text, cv_list)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Matching mislukt: {str(e)}")

    return JSONResponse(content=results)
