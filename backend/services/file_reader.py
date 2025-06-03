import os
from PyPDF2 import PdfReader
from docx import Document

# Функція для зчитування файлів DOCX, PDF, TXT формату
def read_file(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Файл '{file_path}' не знайдено.")

    try:
        if file_path.lower().endswith('.pdf'):
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() or ""
            if not text.strip():
                raise ValueError("PDF-файл не містить тексту.")
            return text

        elif file_path.lower().endswith('.docx'):
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()])
            if not text.strip():
                raise ValueError("Документ не містить тексту.")
            return text

        else:
            encodings = ['utf-8', 'windows-1251', 'cp1252', 'iso-8859-1']
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as file:
                        content = file.read()
                        if not content.strip():
                            raise ValueError("Текстовий файл порожній.")
                        return content
                except UnicodeDecodeError:
                    continue
            raise ValueError("Кодування файлу не розпізнано")
    except Exception as e:
        raise RuntimeError(f"Помилка при зчитуванні файлу: {e}")
