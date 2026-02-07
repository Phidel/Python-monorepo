import requests
import html
import re
import shutil
import sys

destination_folder_path = 'c:\\-\\'

def make_safe_filename(filename):
    # Удаляем недопустимые символы
    safe_filename = re.sub(r'[^\w\s\-]', '', filename)

    # Убираем лишние пробелы
    safe_filename = safe_filename.strip()

    return safe_filename


def SaveMp3(url, filename):
        response = requests.get(url, stream=True)
        if response.status_code != 200:
            print(f"Ошибка при скачивании: {response.status_code} {url}")
            sys.exit()

        filename = make_safe_filename(filename) + '.mp3'
        with open(filename, 'wb') as file:
            for chunk in response.iter_content(chunk_size=1024):
                if chunk:
                    file.write(chunk)
            print(f"сохранен файл {filename}")
        shutil.move(filename, destination_folder_path)


# Отправляем GET-запрос на указанный URL
def xGet(url):
        print(f"Скачиваю {url}")
        response = requests.get(url)

        if response.status_code == 200:
        #with open('output.html', 'w', encoding='utf-8') as file:
        #    file.write(response.text)
        #print("Страница сохранена в файл 'output.html'")
                print (f"скачал {url}")
                return response
        else:
                print(f"Ошибка при скачивании страницы: {response.status_code} {url}")
                sys.exit(1)


def StrAfter(text, substr):
    index = text.find(substr)
    if index != -1:
        return text[index + 1 + len(substr):]
    else:
        return ""

def StrBefore(text, substr):
    index = text.find(substr)

    if index != -1:
        return text[:index]
    else:
        return ""

def reprep(text, start, finish):
    index = text.find(start)

    if index != -1:
        index2 = text.find(finish)
        if index2 == -1:
           return text[index + 1:]
        else:
           return text[index + 1:index2]
    else:
        return ""


def is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False
