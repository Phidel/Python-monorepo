"""
buki_checker.py

- Проверяет /mz/ и /nz/ каждые 10 минут
- Уведомляет:
  1. Если назначенные админом заявки активны (mz).
  2. Если notifications.personal_orders или assigned не пустые (nz).
  3. Если есть заявки с has_response == False (nz).
  4. Всё логируется в файл buki_checker.log через loguru.
"""

import os
import time
import json
import requests
from textwrap import indent, fill
from pathlib import Path
from datetime import datetime
from bs4 import BeautifulSoup
from winotify import Notification, audio
from loguru import logger

LOG_FILE = "buki_checker.log"
logger.remove()  # удалить стандартный обработчик, выводящий на консоль
logger.add(LOG_FILE, rotation="1 week", encoding="utf-8", enqueue=True)
logger.info("=== Запуск Buki Checker ===")

LOGIN_URL = "https://api.buki.com.ua/tutor/login"
PAGE_MZ = "https://buki.com.ua/mz/"              # мои заявки - проверяем есть ли назначенные админом
PAGE_PZ = "https://buki.com.ua/moyi-personalni-zamovlennya/"   # персональные
PAGE_NZ = "https://buki.com.ua/skype_zayavki/"   # новые заявки для отклика - online полный список

OUTPUT_MZ = r"output\mz_page.html"  
OUTPUT_NZ = r"output\nz_page.html" 
OUTPUT_PZ = r"output\pz_page.html"
COOKIES_FILE = "cookies.json"

EMAIL = os.environ.get("BUKI_EMAIL", "xlenchik@gmail.com")
PASSWORD = os.environ.get("BUKI_PASS", "xx651030")

HEADERS = {
    "accept": "application/json, text/plain, */*",
    "content-type": "application/json",
    "origin": "https://buki.com.ua",
    "referer": "https://buki.com.ua/",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36 OPR/95.0.0.0",
}


def save_cookies(session: requests.Session, filename=COOKIES_FILE):
    cookies_dict = requests.utils.dict_from_cookiejar(session.cookies)
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(cookies_dict, f)
    logger.info(f"Куки сохранены в {filename}")


def load_cookies(session: requests.Session, filename=COOKIES_FILE):
    if Path(filename).exists():
        with open(filename, "r", encoding="utf-8") as f:
            cookies_dict = json.load(f)
        session.cookies = requests.utils.cookiejar_from_dict(cookies_dict)
        logger.info(f"Куки загружены из {filename}")
        return True
    return False


def login(session: requests.Session):
    payload = {"email": EMAIL, "password": PASSWORD}
    resp = session.post(LOGIN_URL, json=payload, timeout=15)
    if resp.status_code not in (200, 201):
        logger.error(f"Ошибка логина: {resp.status_code}, {resp.text[:200]}")
        return False
    save_cookies(session)
    logger.success("Успешный логин")
    return True


def get_page(session: requests.Session, url, output_file):
    resp = session.get(url, timeout=15)
    if resp.status_code != 200:
        logger.error(f"Ошибка загрузки {url}: {resp.status_code}, {resp.text[:200]}")
        return None
    with open(output_file, "wb") as f:
        f.write(resp.content)
    return resp.text


def notify(title, message):
    toast = Notification(
        app_id="Buki Checker", 
        title=title, 
        msg=message, 
        duration="short"  # short ~5с, long ~25с
    )
    print(message)
    logger.info(f"Уведомление")
    toast.set_audio(audio.Default, loop=False)
    toast.show()


def check_my_orders(html: str):
    """Проверка страницы mz — активные заявки назначенные админом"""
    if ">Активних заявок в роботі немає<" not in html:
        msg = "⚠️ Есть активные заявки (назначенные админом)!"
        notify("Buki Checker", msg)
        logger.warning(msg)
    else:
        logger.info("На странице mz активных заявок нет.")


def check_new_orders(html: str):
    """Проверка страницы nz — новые заявки"""
    print(datetime.now().strftime("%H:%M:%S"), ' ~' * 50)
    soup = BeautifulSoup(html, "html.parser")
    script_tag = soup.find("script", {"id": "__NEXT_DATA__"})
    if not script_tag:
        logger.error("Не найден JSON в /nz/")
        return

    try:
        data = json.loads(script_tag.string)
    except Exception as e:
        logger.exception(f"Ошибка парсинга JSON: {e}")
        return

    props = data.get("props", {})
    initialProps = props.get("initialProps", {})
    props2 = initialProps.get("props", {})

    # Проверка уведомлений (можно убрать, дублирует)
    notifications = props2.get("notifications", {})
    if notifications.get("personal_orders") or notifications.get("assigned"):
        msg = "⚠️ Есть новые персональные заявки или назначенные!"
        notify("Buki Checker", msg)
        logger.warning(msg)

    # Проверка заявок без отклика
    i = 0
    orders = props2.get("orders", {})
    for section_name in ("online", "offline", "personal"):
        section = orders.get(section_name, {})
        orders_list = section.get("orders", [])
        for order in orders_list:
          if True: # not order.get("has_response", True):
            i += 1
            id = order.get("id", -1)                      # например 1197426
            client = order.get("client_name", "Клиент?")  # Вася Пупкин
            status = order.get("status", -1)              # 3 = онлайн
            answered = order.get("has_response", False)

            subject = ""
            if "lesson_levels" in order:
                lessons = order["lesson_levels"].get("lessons", [])  # {"id": 8, "name": "Математика"}
                if lessons:
                    subject = lessons[0].get("name", "")
                levels = order["lesson_levels"].get("levels", [])
                if levels:
                    subject += " / " + levels[0].get("name", "")     # "Вступ за кордон"

            rate = order.get("rate", {}).get("name", "")    # "900 грн/год"
            info_problem = order.get("info_problem", "")    # текст заказа
            url = f"https://buki.com.ua/zayavka/{id}/"
            
            message = (f"Новая заявка: {client}, {subject}\n" 
                       f"[{i:2}] {'★ уже ответила  ' if answered else
                                  'НОВАЯ '+'★ '*12 + url} \n" + ' '*14 +
                       f"{rate}, {status if status != 3 else 'online'}  {section_name}"
                       f"{'\n' if info_problem else ''}"
                       f"{indent(fill(info_problem, 60),' ' *14)}")
                       
            notify("Buki Checker", message)
            if i < len(orders_list):  # после последнего разделитель не нужен
               print('-' * 55)
            logger.success(message)


def main_loop():
    session = requests.Session()
    session.headers.update(HEADERS)

    if not load_cookies(session):
        if not login(session):
            return

    while True:
        logger.info("=== Новый цикл проверки ===")

        # mz
        html_mz = get_page(session, PAGE_MZ, OUTPUT_MZ)
        if html_mz:
            check_my_orders(html_mz)

        html_pz = get_page(session, PAGE_PZ, OUTPUT_PZ)
        if html_pz:
            check_new_orders(html_pz)

        # nz
        html_nz = get_page(session, PAGE_NZ, OUTPUT_NZ)
        if html_nz:
            check_new_orders(html_nz)

        logger.info("Ожидание 10 минут до следующей проверки...")
        time.sleep(600)  # 10 минут


if __name__ == "__main__":
    main_loop()
