import requests

# URL для входа и целевой страницы
login_url = "https://api.buki.com.ua/tutor/login"
target_url = "https://buki.com.ua/mz/"

# Учётные данные
credentials = {
    "email": "xlenchik@gmail.com",
    "password": "xx651030"
}

# Заголовки из curl 
headers = {
    "authority": "api.buki.com.ua",
    "accept": "application/json, text/plain, */*",
    "accept-language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7,pl;q=0.6",
    "cache-control": "no-cache",
    "content-type": "application/json",
    "origin": "https://buki.com.ua",
    "pragma": "no-cache",
    "referer": "https://buki.com.ua/",
#     "sec-ch-ua": '"Opera";v="95", "Chromium";v="109", "Not;A=Brand";v="24"',
#     "sec-ch-ua-mobile": "?0",
#     "sec-ch-ua-platform": '"Windows"',
#     "sec-fetch-dest": "empty",
#     "sec-fetch-mode": "cors",
#     "sec-fetch-site": "same-site",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36 OPR/95.0.0.0"
}

# Создаём сессию для сохранения cookies
session = requests.Session()

# Шаг 1: Логин через API
print("Выполняем вход...")
response = session.post(login_url, json=credentials, headers=headers)

if response.status_code == 200:
    print("✅ Успешный вход!")
else:
    print(f"❌ Ошибка входа: {response.status_code}")
    print(response.text)
    exit()

# Шаг 2: Запрос защищённой страницы
print("Запрашиваем страницу /mz/...")
mz_response = session.get(target_url)

# Шаг 3: Сохранение в файл
with open("mz_page1.html", "w", encoding="utf-8") as f:
    f.write(mz_response.text)
# with open("mz_page.html", "wb") as f:
#     f.write(mz_response.content)

print("📄 Страница сохранена в mz_page.html")

