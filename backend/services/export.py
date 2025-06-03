from docx import Document
from fpdf import FPDF
from io import BytesIO
import os
import textwrap


# Функція для редагування тексту
def sanitize_text(text):
    if not isinstance(text, str):
        return ""
    return text.replace('\n', ' ').replace('\r', '').strip()


# Функція для генерації PDF-файлу
def generate_pdf(tests):
    buffer = BytesIO()
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # один уровень вверх (из services)
    FONT_PATH = os.path.join(BASE_DIR, "assets", "fonts", "FreeSerif", "FreeSerif.ttf")
    print(BASE_DIR)
    print(FONT_PATH)
    pdf.add_font("FreeSerif", "", FONT_PATH, uni=True)
    pdf.set_font("FreeSerif", size=12)

    try:
        for idx, test in enumerate(tests):
            question = sanitize_text(test.get("question", ""))
            wrapped_question = textwrap.wrap(f"{idx + 1}. {question}", width=90)
            for line in wrapped_question:
                pdf.cell(0, 10, line, ln=1)

            options = test.get("options", {})
            sorted_keys = sorted(options.keys(), key=lambda x: int(x))
            for i, key in enumerate(sorted_keys):
                value = sanitize_text(options[key])
                option_text = f"{chr(97 + i)}) {value}"
                wrapped_option = textwrap.wrap(option_text, width=90)
                for line in wrapped_option:
                    pdf.cell(10)
                    pdf.cell(0, 10, line, ln=1)

            correct_option = test.get("correct_option", 0)
            correct_letter = chr(96 + correct_option) if 1 <= correct_option <= 4 else "?"
            pdf.cell(0, 10, f"Правильна відповідь: {correct_letter}", ln=1)
            pdf.ln(5)

        pdf_bytes = pdf.output(dest="S").encode("latin1")
        buffer.write(pdf_bytes)
        buffer.seek(0)
        return buffer.getvalue()

    except Exception as e:
        print(f"Помилка при генерації PDF: {e}")
        raise


# Функція для генерації DOCX-файлу
def generate_docx(tests):
    doc = Document()
    options_output = ['a', 'b', 'c', 'd']

    for idx, test in enumerate(tests):
        doc.add_paragraph(f"{idx + 1}. {test['question']}")

        options = test.get("options", {})
        for i, (key, value) in enumerate(options.items()):
            doc.add_paragraph(f"  {chr(97 + i)}) {value}")

        correct_option = test.get("correct_option", 0)
        doc.add_paragraph(f"Правильна відповідь: {options_output[int(correct_option) - 1]}")
        doc.add_paragraph()

    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
