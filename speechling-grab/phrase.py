import requests
from bs4 import BeautifulSoup
import json
import html
from utils import *
import pyperclip

def GetPhrase(url):
  response = xGet(url)

  soup = BeautifulSoup(response.text, 'html.parser')

  script = soup.find('script', {'type': 'application/ld+json'})

  if script:
        # Извлекаем текст из скрипта
        json_text = script.string
        
        # Преобразуем текст в объект Python
        json_obj = json.loads(json_text)
        
        url = json_obj.get('contentUrl', 'Свойство contentUrl не найдено')
        sentence = json_obj.get('transcript', 'Свойство transcript не найдено')
        sentence = html.unescape(sentence)

        print(url)
        print(sentence)
        #pyperclip.copy(sentence)
        
        # Сохраняем объект в файл test.json
        # with open('test.json', 'w', encoding='utf-8') as file:
        #    json.dump(json_obj, file, ensure_ascii=False, indent=4)
        # print("Объект успешно сохранен в файл 'test.json'")

        SaveMp3(url, sentence)    # 4 варианта голосов
        #SaveMp3(url.replace('/male/','/female/'), sentence + '2')
        #SaveMp3(url.replace('/english','/englishb'), sentence + '3')
        SaveMp3(url.replace('/english','/englishb').replace('/male/','/female/'), sentence + '4')

  else:
        print("Скрипт с типом 'application/ld+json' не найден на странице")

