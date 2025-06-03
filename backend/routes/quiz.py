from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import StreamingResponse
import os
import shutil
import uuid
import io
from typing import List, Dict

from services.quiz_generator import generate_quiz
from services.google_form import create_google_form
from services.export import generate_pdf, generate_docx

router = APIRouter()

UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads"))
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Обробляє завантаження файлу, генерує тести та створює Google Форму
@router.post("/generate-quiz")
async def generate_quiz_api(
    file: UploadFile = File(...),
    questions: int = Form(...),
    note: str = Form("")
):
    if questions < 1 or questions > 50:
        raise HTTPException(status_code=400, detail="Кількість питань має бути від 1 до 50")

    allowed_ext = ['.pdf', '.docx', 'doc', '.txt']
    if not any(file.filename.lower().endswith(ext) for ext in allowed_ext):
        raise HTTPException(status_code=400, detail="Непідтримуваний формат файлу")

    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}_{file.filename}")

    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        quiz_data = generate_quiz(file_path, question_number=questions, user_prompt=note)
        form_url = create_google_form(quiz_data)

        return {
            "tests": quiz_data[0]["tests"],
            "form_url": form_url
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)

# Генерує PDF-файл зі списку тестів і повертає його як відповідь
@router.post("/download-pdf")
async def download_pdf(request: Request):
    data = await request.json()
    tests: List[Dict] = data.get("tests")

    if not tests:
        raise HTTPException(status_code=400, detail="Дані тестів відсутні")

    try:
        pdf_bytes = generate_pdf(tests)
        return StreamingResponse(io.BytesIO(pdf_bytes), media_type="application/pdf", headers={
            "Content-Disposition": "attachment; filename=tests.pdf"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Генерує DOCX-файл зі списку тестів і повертає його як відповідь
@router.post("/download-docx")
async def download_docx(request: Request):
    data = await request.json()
    tests: List[Dict] = data.get("tests")

    if not tests:
        raise HTTPException(status_code=400, detail="Дані тестів відсутні")

    try:
        docx_bytes = generate_docx(tests)
        return StreamingResponse(io.BytesIO(docx_bytes), media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document", headers={
            "Content-Disposition": "attachment; filename=tests.docx"
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
