import requests
from datetime import datetime, time
from blessed import Terminal
import sys

t = Terminal()

offset = 2

url = "https://www.dtek-oem.com.ua/ua/ajax"

headers = {
    "authority": "www.dtek-oem.com.ua",
    "accept": "application/json, text/javascript, */*; q=0.01",
    "accept-language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7,pl;q=0.6",
    "cache-control": "no-cache",
    "content-type": "application/x-www-form-urlencoded; charset=UTF-8",
    "cookie": "Domain=dtek-oem.com.ua; _language=4feef5ffdc846bbf9c35c97292b7b3e6c48117a536a6462b530e0984a39d6bd4a%3A2%3A%7Bi%3A0%3Bs%3A9%3A%22_language%22%3Bi%3A1%3Bs%3A2%3A%22uk%22%3B%7D; _csrf-dtek-oem=58a8701e801c995f6016ca192fec88b9a403a67b3588fab22b995a244f66508ea%3A2%3A%7Bi%3A0%3Bs%3A14%3A%22_csrf-dtek-oem%22%3Bi%3A1%3Bs%3A32%3A%22nfYhBu2pxQfVM1jklv2o9r4OxBAljKTa%22%3B%7D; visid_incap_2398477=bsXSZtXOTyKp5x42jAFbkL24C2kAAAAAQUIPAAAAAABRL8QQ85q4x81riXYQ7Era; _gid=GA1.3.2090240485.1762375872; incap_ses_686_2398477=5+5wY+ezqWFSddK3yCmFCa/bDGkAAAAANaKtR3lJUCM1mKPTdH1Lvg==; incap_ses_688_2398477=RTj0P3IaTl8APvFEyESMCfAJDWkAAAAAhAnTgF7b3xvS5jJDWXkFGw==; incap_ses_689_2398477=ZX25MOs5J3DLgL+URNKPCcS5DWkAAAAACxhk37XkX712s0hnWHI/1g==; dtek-oem=glms7a1bc3ja8usrqs5muf8nh2; incap_ses_789_2398477=uFtQVVGJ5GTLLZtseRfzCnnTD2kAAAAAasgF9FnF6E/7At+eQ5a6Wg==; _ga_B5BT53GY2T=GS2.1.s1762644858$o6$g0$t1762644858$j60$l0$h0; _ga=GA1.3.2073304360.1762375871; _gat_gtag_UA_141782039_1=1; incap_wrt_377=idMPaQAAAABZNTIVGgAI+QIQ7aqul4kBGLWpv8gGIAIo+aa/yAYwATgkHytmVyDjgSW+EvZ/d94=",
    "origin": "https://www.dtek-oem.com.ua",
    "pragma": "no-cache",
    "referer": "https://www.dtek-oem.com.ua/ua/shutdowns",
    "sec-ch-ua": '"Opera";v="95", "Chromium";v="109", "Not;A=Brand";v="24"',
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": '"Windows"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/109.0.0.0 Safari/537.36 OPR/95.0.0.0",
    "x-csrf-token": "I_ZX4O6ZRsT9KmtmCltgWx9ESHTeNinQQwIOD6h2EItNkA6IrOx0tIV7DTBHagowczJ6G-dEHZ87QE9jwj1E6g==",
    "x-requested-with": "XMLHttpRequest",
}

data = {
    "method": "getHomeNum",
    "data[0][name]": "city",
    "data[0][value]": "м. Одеса",
    "data[1][name]": "street",
    "data[1][value]": "вул. Палія Семена",
    "data[2][name]": "updateFact",
    #   "data[2][value]": "08.11.2025 22:41",
    "data[2][value]": datetime.now().strftime("%d.%m.%Y %H:%M"),
}

response = requests.post(url, headers=headers, data=data)

if response.status_code != 200:
    print(response.status_code)
    print(response.text)
    sys.exit()

print(response.text[:11])
with open(r"output\last_request.json", "w", encoding="utf-8") as f:
    f.write(response.text)

if response.text[:11] == "<html style":
    print('!!!')
    sys.exit()

o = response.json()
d70 = o.get("data").get(
    "70"
)  # массив из одного, двух или трех элементов ["GPV2.1", "GPV3.1"] (например Палия 120 - 3 элемента)
reason = d70.get("sub_type_reason")[0]  # "GPV2.1"
today = str(o.get("fact").get("today"))

if o.get("fact").get('data'):
   tomorrow = list(o.get("fact").get('data').keys())[1]
   fact = o.get("fact").get("data").get(today).get(reason)
   fact2 = o.get("fact").get("data").get(tomorrow).get(reason)
else:
   fact = None
    
update = o.get("fact").get("update")

print(d70)
print("Обновлено: ", update)

now = datetime.now()
print("Сейчас ", now.strftime("%H:%M  %A"), "\n")

"""
data: {
      "120": {
         "sub_type": "",
         "start_date": "",
         "end_date": "",
         "type": "",
         "sub_type_reason": ["GPV3.1", "GPV6.1", "GPV5.1"],
         "voluntarily": null
      },

     "70": {
         'sub_type': 'Стабілізаційне відключення (Згідно графіку погодинних відключень)',
         'start_date': '01:30 09.11.2025',
         'end_date': '05:00 09.11.2025',
         'type': '2',
         'sub_type_reason': ['GPV2.1'],
         'voluntarily': None
     }
fact.data.today.'GPV2.1' :
{'1': 'yes', '2': 'second', '3': 'no', '4': 'no', '5': 'no', '6': 'yes', '7': 'yes', '8': 'yes', '9': 'yes', '10': 'yes', '11': 'yes', '12': 'yes', '13': 'no', '14': 'no', '15': 'no', '16': 'no', '17': 'no', '18': 'no', '19': 'no', '20': 'yes', '21': 'yes', '22': 'yes', '23': 'second', '24': 'no'}      

это часы. 1 - это время с 0:00 до 1:00, 2 - это время с 1:00 до 2:00 и т.д.. 
Значения 'no' - полный час, 'first' - первые 30 минут часа, 'second' - вторые 30 минут часа. 'yes' - игнорировать 
Представить в человекочитаемом виде
например здесь 1:30 - 5:00 (3.5 час), 12:00 - 19:00 (7 час), 22:30-0:00 (1.5 час)

"""


def getPeriods(data):
    intervals = []
    start = None

    for i in range(1, 25):
        val = data[str(i)]
        hour_start = i - 1
        hour_end = i

        if val == "no" or val == "maybe":  # полный час
            if start is None:
                start = hour_start
            end = hour_end
        elif val == "first" or val == "mfirst":  # первые 30 мин
            if start is None:
                start = hour_start
            end = hour_start + 0.5
        elif val == "second" or val == "msecond":  # вторые 30 мин
            if start is None:
                start = hour_start + 0.5
            end = hour_end
        else:  # yes — пропуск
            if start is not None:
                intervals.append((start, end))
                start = None

    # если отключение до конца суток
    if start is not None:
        intervals.append((start, end))
    return intervals


# форматирование
def fmt(h):
    h += offset
    h = h % 24
    h_int = int(h)
    m = int((h - h_int) * 60)
    return f"{h_int:02d}:{m:02d}"


def printIntervals(intervals, color=t.white):
    print(color + "----------------------------------------")
    current_hour = (24 + now.hour - offset) % 24 + now.minute / 60
    total = 0
    for start, end in intervals:
        # интервал может переходить через полночь
        in_interval = (start <= current_hour < end) if end > start else (current_hour >= start or current_hour < end)

        dur = end - start
        total += dur
        print(f"{fmt(start)} - {fmt(end)} ({dur:.1f} час)", end="")
        if in_interval:
            print(" ★ Включат через ", int(end - current_hour), "час", int((end - current_hour) * 60 % 60), "мин")
        else:
            print()
    print("----------------------------------------")
    print(f"Всего {total:.1f}\n", t.normal)


def printChart(data, ch = "X"):
    s = "-  --  --02--03--04--05--06--07--08--09--10--11--12--13--14--15--16--17--18--19--20--21--22--23--24--01--02-\n"
    s += " " * 4 * offset
    
    current_hour =  (24 + now.hour - offset) % 24 + now.minute / 60
    for i in range(1, 25):
        val = data[str(i)]

        if val == "no" or val == "maybe":  # полный час
            s += '('+ch * 2+')'
        elif val == "first" or val == "mfirst":  # первые 30 мин
            s += (ch * 2).lower() + "  "
        elif val == "second" or val == "msecond":  # вторые 30 мин
            s += "  " + (ch * 2).lower()
        else:  # yes — свет есть
            s += " " * 4
    s += "\n" + "." * 4 * offset + "." * int(current_hour * 4) + '^' + '.' * (98 - int(current_hour * 4))
    return s

if fact:
    intervals = getPeriods(fact)
    printIntervals(intervals)

    chart = printChart(fact)
    print(t.bright_green + chart)

    with open(r"output\last_chart.txt", "a") as f:
        f.write(chart+ '\n')
    
    chart2 = printChart(fact2)
    print(t.bright_yellow + chart2)

print(t.yellow + "\nПлан" + t.normal)

# /preset/data/GPV2.1/4
plan = o.get("preset").get("data").get(reason).get(str(now.isoweekday()))
intervals = getPeriods(plan)
printIntervals(intervals, t.yellow)


t.inkey()
