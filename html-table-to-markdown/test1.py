from bs4 import BeautifulSoup

# HTML таблица
html_table = """
<table>
  <tr>
    <th>Header 1</th>
    <th>Header 2</th>
  </tr>
  <tr>
    <td>Row 1, Cell 1</td>
    <td>Row 1, Cell 2</td>
  </tr>
  <tr>
    <td>Row 2, Cell 1</td>
    <td>Row 2, Cell 2</td>
  </tr>
</table>
"""

# Парсинг HTML
soup = BeautifulSoup(html_table, 'html.parser')

# Получение строк и столбцов таблицы
rows = soup.find_all('tr')
markdown_table = ""

# Преобразование таблицы в формат Markdown
for row in rows:
    cells = row.find_all(['th', 'td'])
    row_text = "|" + "|".join([cell.get_text() for cell in cells]) + "|"
    markdown_table += f"{row_text}\n"

print(markdown_table)
