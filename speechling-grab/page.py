from utils import *
from phrase import *
import re

url = 'https://speechling.com/dictionary/english/basic-questions/3'

if len(sys.argv) > 1:
  url = sys.argv[1]
else:
  print('укажите url страницы со ссылками')
  sys.exit()

response = xGet(url)

s = response.text

# <p><a href="/how-to/how-to-say-what-do-they-study-in-english-1650">What do they study? (What do they study?)</a></p>
start_delimiter = "<p><a href=\"/how-to/"
end_delimiter = "</a>"

matches = re.findall(f"{re.escape(start_delimiter)}(.*?){re.escape(end_delimiter)}", s)

for match in matches:
    print(match)
    url = "https://speechling.com/how-to/" + StrBefore(match, "\"")
    text = reprep(match, ">", "(").strip()
    print("  "+url)
    print("  "+text)
    GetPhrase(url)