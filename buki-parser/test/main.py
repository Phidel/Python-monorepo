"""
логинится в API Buki, затем получает страницу https://buki.com.ua/mz/
и сохраняет HTML в файл mz_page.html

- Если сайт возвращает токен, скрипт автоматически подставит его в Authorization.
"""

import os
import sys
import json
import requests

# --- Конфигурация ---
LOGIN_URL = "https://api.buki.com.ua/tutor/login"
TARGET_PAGE = "https://buki.com.ua/mz/"
OUTPUT_FILE = "mz_page.html"

# замените эти значения или установите окруж. переменные BUKI_EMAIL / BUKI_PASS
EMAIL = os.environ.get("BUKI_EMAIL", "xlenchik@gmail.com")
PASSWORD = os.environ.get("BUKI_PASS", "xx651030")

# Базовые заголовки (взяты из curl). Не обязательно передавать cookie: лучше дать requests управлять сессией.
HEADERS = {
    "accept": "application/json, text/plain, */*",
    "accept-language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7,pl;q=0.6",
    "cache-control": "no-cache",
    "content-type": "application/json",
    "origin": "https://buki.com.ua",
    "referer": "https://buki.com.ua/",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36 OPR/95.0.0.0",
    # sec-* заголовки обычно не обязательны при запросах с requests
}

def login_and_get_page(email: str, password: str):
    session = requests.Session()
    session.headers.update(HEADERS)

    payload = {"email": email, "password": password}

    try:
        resp = session.post(LOGIN_URL, json=payload, timeout=15)
    except requests.RequestException as e:
        print("Ошибка при соединении с login API:", e, file=sys.stderr)
        return False

    # Небольшая диагностика
    print("Login response status:", resp.status_code)
    # Попробуем интерпретировать JSON-ответ (если он есть)
    token = None
    try:
        j = resp.json()
        print("Login response JSON keys:", list(j.keys()) if isinstance(j, dict) else type(j))
        #  ['status', 'status_code', 'data', 'auth']
        #  status = 'success', status_code = 200, data = {'id': 41532}, auth = {'client': False, 'tutor': 41532, ...
        # Частые варианты: {"token":"..."} или {"accessToken":"..."} или {"data": {"token": "..."}}
        if isinstance(j, dict):
            for key in ("token", "accessToken", "access_token"):
                if key in j and isinstance(j[key], str):
                    token = j[key]
                    break
            # Иногда токен в data
            if token is None and "data" in j and isinstance(j["data"], dict):
                for key in ("token", "accessToken", "access_token"):
                    if key in j["data"] and isinstance(j["data"][key], str):
                        token = j["data"][key]
                        break
    except ValueError:
        # не JSON — возможно сайт вернул ошибку в HTML или пустой ответ
        print("Login response is not JSON (or invalid JSON).")

    if resp.status_code not in (200, 201):
        print("Login, похоже, не удался. Код:", resp.status_code, "Текст ответа:", resp.text[:400], file=sys.stderr)
        # можно вернуть False или попытаться всё равно получить страницу (иногда сессия всё равно установлена через Set-Cookie)
        return False

    # Если получили токен, добавим Authorization в заголовки сессии
    if token:
        print("Найден токен в ответе, используем Authorization Bearer.")
        session.headers.update({"Authorization": f"Bearer {token}"})
    else:
        # Если токен не найден, вероятно авторизация через cookie (Set-Cookie установлена сессией)
        print("Токен в ответе не найден. Будем полагаться на cookies, установленные сервером:", session.cookies.get_dict())

    # Теперь получаем целевую страницу
    try:
        page_resp = session.get(TARGET_PAGE, timeout=15)
    except requests.RequestException as e:
        print("Ошибка при запросе целевой страницы:", e, file=sys.stderr)
        return False

    print("Target page status:", page_resp.status_code)
    if page_resp.status_code != 200:
        print("Не удалось получить страницу. Код:", page_resp.status_code, "Ответ (первые 400 символов):", page_resp.text[:400], file=sys.stderr)
        # Можно сохранить даже при ошибке, но обычно лучше остановиться.
        return False

    # Сохраняем в файл (в бинарном режиме, т.к. может быть любая кодировка)
    try:
#         with open(OUTPUT_FILE, "wb") as f:
#             f.write(page_resp.content)
        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            f.write(page_resp.text)
        print(f"Страница сохранена в {OUTPUT_FILE} (размер {len(page_resp.content)} байт).")
    except IOError as e:
        print("Ошибка при записи файла:", e, file=sys.stderr)
        return False

    return True


if __name__ == "__main__":
    ok = login_and_get_page(EMAIL, PASSWORD)
    if not ok:
        sys.exit(1)
