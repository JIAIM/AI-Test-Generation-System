import pytest
import os
import sys
import json
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from backend.services.export import generate_pdf, generate_docx
from backend.services.file_reader import read_file
from backend.services.google_form import create_google_form
from backend.services.quiz_generator import generate_quiz, extract_json_array
from backend.main import app

client = TestClient(app)

# Тестові дані
sample_tests = [
    {
        "question": "Що таке Python?",
        "options": {
            "1": "Змія",
            "2": "Мова програмування",
            "3": "Автомобіль",
            "4": "Операційна система"
        },
        "correct_option": 2
    }
]


# Перевірка: генерація PDF повертає байти
def test_generate_pdf_returns_bytes():
    result = generate_pdf(sample_tests)
    assert isinstance(result, bytes)
    assert len(result) > 0


# Перевірка: генерація PDF повертає байти
def test_generate_docx_returns_bytes():
    result = generate_docx(sample_tests)
    assert isinstance(result, bytes)
    assert len(result) > 0


# Перевірка: читання звичайного текстового файлу
def test_read_txt_file(tmp_path):
    file_path = tmp_path / "test.txt"
    file_path.write_text("Це тестовий файл.", encoding="utf-8")
    content = read_file(str(file_path))
    assert "тестовий файл" in content


# Перевірка: читання DOCX файлу
def test_read_docx_file(tmp_path):
    from docx import Document
    doc = Document()
    doc.add_paragraph("Привіт з docx!")
    path = tmp_path / "test.docx"
    doc.save(path)
    content = read_file(str(path))
    assert "Привіт" in content


# Перевірка: читання PDF файлу
def test_read_pdf_file(tmp_path):
    from fpdf import FPDF
    pdf = FPDF()
    pdf.add_page()
    font_path = "backend/assets/fonts/FreeSerif/FreeSerif.ttf"
    pdf.add_font("FreeSerif", "", font_path, uni=True)
    pdf.set_font("FreeSerif", size=12)
    pdf.cell(200, 10, txt="PDF текст", ln=True)
    path = tmp_path / "test.pdf"
    pdf.output(str(path))
    content = read_file(str(path))
    assert "PDF" in content


# Перевірка: успішне створення Google-форми
@patch("backend.services.google_form.requests.post")
def test_create_google_form_success(mock_post):
    mock_post.return_value.status_code = 200
    mock_post.return_value.text = "https://form.link"
    url = create_google_form(sample_tests)
    assert "https://form" in url


# Перевірка: успішна генерація тестів через мок клієнт
@patch("backend.services.quiz_generator.Client")
@patch("backend.services.quiz_generator.read_file")
def test_generate_quiz_success(mock_read, mock_client):
    mock_read.return_value = "some text"
    mock_response = MagicMock()
    mock_response.choices = [MagicMock(message=MagicMock(content="""
        [
            {
                "tests": [
                    {
                        "number": 1,
                        "question": "Що таке Python?",
                        "options": {
                            "1": "Змія",
                            "2": "Мова програмування",
                            "3": "Автомобіль",
                            "4": "ОС"
                        },
                        "correct_option": 2
                    }
                ]
            }
        ]
    """))]
    mock_client.return_value.chat.completions.create.return_value = mock_response
    result = generate_quiz("file.pdf", question_number=1)
    assert isinstance(result, list)
    assert result[0]["tests"][0]["question"]


# Перевірка: успішне вилучення JSON-масиву з тексту
def test_extract_json_array_success():
    text = """
    some text before the JSON
    [{"tests":[{"number":1,"question":"What is Python?"}]}] some text after
    """
    result = extract_json_array(text)
    json_data = json.loads(result)
    assert json_data[0]["tests"][0]["question"] == "What is Python?"


# Перевірка: обробка ситуації, коли JSON-масив не знайдено
def test_extract_json_array_failure():
    text = "No JSON here!"
    with pytest.raises(ValueError):
        extract_json_array(text)


# Перевірка: успішна генерація тесту з PDF-файлу
def test_generate_quiz_valid_file():
    with open("backend/tests/test_files/sample.pdf", "rb") as file:
        response = client.post(
            "/api/generate-quiz",
            files={"file": ("sample.pdf", file, "application/pdf")},
            data={"questions": 5, "note": "Контрольна робота"}
        )
    assert response.status_code == 200
    json_data = response.json()
    assert "tests" in json_data
    assert "form_url" in json_data


# Перевірка: помилка при завантаженні файлу з недійсним розширенням
def test_generate_quiz_invalid_extension():
    with open("backend/tests/test_files/image.jpg", "rb") as file:
        response = client.post(
            "/api/generate-quiz",
            files={"file": ("image.jpg", file, "application/octet-stream")},
            data={"questions": 5}
        )
    assert response.status_code == 400
    assert "Непідтримуваний формат файлу" in response.json()["detail"]


# Перевірка: помилка при занадто великій кількості питань
def test_generate_quiz_invalid_question_count():
    with open("backend/tests/test_files/sample.pdf", "rb") as file:
        response = client.post(
            "/api/generate-quiz",
            files={"file": ("sample.pdf", file, "application/pdf")},
            data={"questions": 100}
        )
    assert response.status_code == 400
    assert "Кількість питань має бути від 1 до 50" in response.json()["detail"]


# Перевірка: генерація PDF — помилка при відсутності даних
def test_download_pdf_empty_data():
    response = client.post("/api/download-pdf", json={})
    assert response.status_code == 400
    assert "Дані тестів відсутні" in response.json()["detail"]


# Перевірка: успішна генерація PDF з валідними даними
def test_download_pdf_success():
    json_data = {
        "tests": [
            {
                "question": "Що таке Python?",
                "options": {
                    "1": "Змія",
                    "2": "Мова програмування",
                    "3": "Автомобіль",
                    "4": "ОС"
                },
                "correct_option": 2
            }
        ]
    }

    response = client.post("/api/download-pdf", json=json_data)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert len(response.content) > 0


# Перевірка: генерація DOCX — помилка при відсутності даних
def test_download_docx_empty_data():
    response = client.post("/api/download-docx", json={})
    assert response.status_code == 400
    assert "Дані тестів відсутні" in response.json()["detail"]


# Перевірка: успішна генерація DOCX з валідними даними
def test_download_docx_success():
    json_data = {
        "tests": [
            {
                "question": "Що таке Python?",
                "options": {
                    "1": "Змія",
                    "2": "Мова програмування",
                    "3": "Автомобіль",
                    "4": "ОС"
                },
                "correct_option": 2
            }
        ]
    }

    response = client.post("/api/download-docx", json=json_data)
    assert response.status_code == 200
    assert response.headers["content-type"] == (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    assert len(response.content) > 0


# Перевірка: генерація тесту з текстового файлу
def test_generate_quiz_valid_txt_file():
    with open("backend/tests/test_files/Povist-mynulyh-lit.txt", "rb") as file:
        response = client.post(
            "/api/generate-quiz",
            files={"file": ("Povist-mynulyh-lit.txt", file, "text/plain")},
            data={"questions": 3}
        )
    assert response.status_code == 200
    json_data = response.json()
    assert "tests" in json_data
    assert "form_url" in json_data


# Перевірка: генерація тесту з DOCX-файлу
def test_generate_quiz_valid_docx_file():
    with open("backend/tests/test_files/test3.docx", "rb") as file:
        response = client.post(
            "/api/generate-quiz",
            files={"file": (
                "test3.docx", file, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
            data={"questions": 2}
        )
    assert response.status_code == 200
    json_data = response.json()
    assert "tests" in json_data
    assert "form_url" in json_data


# Перевірка: генерація тесту з великого PDF-файлу
def test_generate_quiz_large_pdf_file():
    with open("backend/tests/test_files/test4.pdf", "rb") as file:
        response = client.post(
            "/api/generate-quiz",
            files={"file": ("test4.pdf", file, "application/pdf")},
            data={"questions": 10}
        )
    assert response.status_code == 200
    json_data = response.json()
    assert "tests" in json_data
    assert "form_url" in json_data


# Перевірка: помилка при відсутньому параметрі кількості питань
def test_generate_quiz_missing_questions_param():
    with open("backend/tests/test_files/sample.pdf", "rb") as file:
        response = client.post(
            "/api/generate-quiz",
            files={"file": ("sample.pdf", file, "application/pdf")},
            data={}
        )
    assert response.status_code == 422
