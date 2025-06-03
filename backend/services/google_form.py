import requests

GOOGLE_SCRIPT_URL = "https://script.google.com/macros/s/AKfycbyFsyOVA43rT4aZgQ59bGCFZT0z5SbNBN0n4wi5JBWxDW-kdboZeFCd35JlHi9SIhfADA/exec"

# Функція для генерації Google Form з використання Google Scripte
def create_google_form(quiz_data):

    response = requests.post(
        GOOGLE_SCRIPT_URL,
        json={'tests': quiz_data}
    )

    if response.status_code == 200:
        return response.text
    else:
        raise Exception("Помилка при створенні Google Форми: " + response.text)
