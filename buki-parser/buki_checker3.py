#!/usr/bin/env python3
"""
buki_checker.py

- Логинится в Buki через API (если нет cookies.json).
- Сохраняет куки в cookies.json.
- Каждые 10 минут проверяет https://buki.com.ua/mz/
- Если в тексте НЕТ строки "Активних заявок в роботі немає", выдаёт toast-уведомление в Windows
"""

import os
import sys
import time
import json
import requests
from pathlib import Path
from winotify import Notification, audio

LOGIN_URL = "https://api.buki.com.ua/tutor/login"
TARGET_PAGE = "https://buki.com.ua/mz/"
OUTPUT_FILE = "mz_page.html"
COOKIES_FILE = "cookies.json"

EMAIL = os.environ.get("BUKI_EMAIL", "xlenchik@gmail.com")
PASSWORD = os.environ.get("BUKI_PASS", "xx651030")

HEADERS = {
    "accept": "application/json, text/plain, */*",
    "content-type": "application/json",
    "origin": "https://buki.com.ua",
    "referer": "https://buki.com.ua/",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36 OPR/95.0.0.0",
}


def save_cookies(session: requests.Session, filename=COOKIES_FILE):
    cookies_dict = requests.utils.dict_from_cookiejar(session.cookies)
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(cookies_dict, f)
    print(f"Куки сохранены в {filename}")


def load_cookies(session: requests.Session, filename=COOKIES_FILE):
    if Path(filename).exists():
        with open(filename, "r", encoding="utf-8") as f:
            cookies_dict = json.load(f)
        session.cookies = requests.utils.cookiejar_from_dict(cookies_dict)
        print(f"Куки загружены из {filename}")
        return True
    return False


def login(session: requests.Session):
    payload = {"email": EMAIL, "password": PASSWORD}
    resp = session.post(LOGIN_URL, json=payload, timeout=15)
    if resp.status_code not in (200, 201):
        print("Ошибка логина:", resp.status_code, resp.text[:200], file=sys.stderr)
        return False
    save_cookies(session)
    print("Успешный логин")
    return True


def get_page(session: requests.Session):
    resp = session.get(TARGET_PAGE, timeout=15)
    if resp.status_code != 200:
        print("Ошибка загрузки страницы:", resp.status_code, resp.text[:200])
        return None
    with open(OUTPUT_FILE, "wb") as f:
        f.write(resp.content)
    return resp.text


def notify_active_requests():
    toast = Notification(
        app_id="Buki Checker",
        title="Есть активные заявки!",
        msg="Зайдите в кабинет на Buki",
        duration="long"  # short ~5с, long ~25с
    )
    toast.set_audio(audio.Default, loop=False)
    toast.show()
    
def main_loop():
    session = requests.Session()
    session.headers.update(HEADERS)

    if not load_cookies(session):
        if not login(session):
            return

    while True:
        html = get_page(session)
        if html:
            if ">Активних заявок в роботі немає<" not in html:
                print("⚠️ Есть активные заявки!")
                notify_active_requests()
            else:
                print("✓ Активных заявок нет")

        time.sleep(600)  # 10 минут


if __name__ == "__main__":
    main_loop()
