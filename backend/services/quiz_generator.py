import json
import re
from warnings import filterwarnings
from g4f.client import Client

from services.file_reader import read_file

# Функція Витягує JSON-масив із тексту
def extract_json_array(text: str) -> str:
    """
    Витягує JSON-масив із тексту, навіть якщо є зайвий текст.
    """
    match = re.search(r'\[\s*{.*?}\s*\]', text, re.DOTALL)
    if not match:
        raise ValueError("Не вдалося знайти JSON у відповіді моделі.")
    return match.group(0)

# Функція для генерації тестів
def generate_quiz(file_path, question_number=20, user_prompt=""):
    filterwarnings("ignore", category=RuntimeWarning)

    if not isinstance(question_number, int) or not (1 <= question_number <= 50):
        raise ValueError("Кількість питань повинна бути цілим числом від 1 до 50.")

    text = read_file(file_path)
    client = Client()

    json_example = """
            [
                {
                    "tests": [
                        {
                            "number": 1,
                            "question": "question",
                            "options": {
                                "1": "option1",
                                "2": "option2",
                                "3": "option3",
                                "4": "option4"
                            },
                            "correct_option": 3
                        },
                        {
                            "number": 2,
                            "question": "question",
                            "options": {
                                "1": "option1",
                                "2": "option2",
                                "3": "option3",
                                "4": "option4"
                            },
                            "correct_option": 1
                        }
                    ]
                }
            ]
            """

    user_prompt_section = f"Ось побажання стосовно тестів від користувача - {user_prompt}" if user_prompt else ""

    prompt = f"""
               БУДЬ ЛАСКА, ВІДПОВІДАЙ ТІЛЬКИ ТАК ЯК ПОКАЗАНО БУДЕ ДАЛІ В JSON ФОРМАТІ БЕЗ ЗАЙВИХ ПОВІДОМЛЕНЬ 
               На основі наступного тексту, згенеруй {question_number} тестових питань із однією правильною відповіддю
               та декількома варіантами. Основа мова тесту - українська. Дозволяється використання інших мов, якщо це
               коректно.
               {user_prompt_section}
               Дозволяється проявити креатив до запитань та відповідей, щоб вони були більш складними та заплутаними:

               {text}

               Ось як повинно виглядати тест:
               Питання: [текст питання]
               Варіанти:
               1. [варіант 1]
               2. [варіант 2]
               3. [варіант 3]
               4. [варіант 4]
               Відповідь: [номер правильного варіанту]

               Твою відповідь має бути строкою, що виглядає як формат json який виглядає наступним чином:

               {json_example}
               """
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[{"role": "user", "content": prompt}]
        )
        response_text = response.choices[0].message.content

        extracted_json = extract_json_array(response_text)

        quiz_data = json.loads(response_text)

        if not isinstance(quiz_data, list) or not quiz_data[0].get("tests"):
            raise ValueError("Некоректна структура JSON: відсутній ключ 'tests'.")

        return quiz_data

    except json.JSONDecodeError as e:
        raise ValueError(f"Невірний формат JSON: {e}")
    except Exception as e:
        print(e)
        raise RuntimeError(f"Помилка при генерації тесту: {e}")
