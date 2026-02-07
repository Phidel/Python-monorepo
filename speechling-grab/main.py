from phrase import *
import sys

# URL страницы, которую вы хотите скачать
url = 'https://speechling.com/how-to/how-to-say-im-worried-too-in-english-1314'

if len(sys.argv) > 1:
  url = sys.argv[1]
else:
  print('укажите url')
  sys.exit()

GetPhrase(url)

