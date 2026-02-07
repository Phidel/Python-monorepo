import re

def split_row(row):
    """
    Разбивает строку dokuwiki-таблицы на ячейки.
    Разделители: | и ^
    Экранированные последовательности %%...%% и $...$ игнорируются как неделимые фрагменты.
    """
    cells = []
    buf = []
    i = 0
    n = len(row)

    def is_sep(ch):
        return ch in ['|', '^']

    while i < n:     #  цикл по строке
        ch = row[i]

        # --- экранированный блок %%...%% ---
        if row.startswith("%%", i):
            j = row.find("%%", i + 2)
            if j == -1:
                # нет закрывающего — считаем до конца
                buf.append(row[i:])
                break
            buf.append(row[i:j+2])
            i = j + 2
            continue

        # --- формула $...$ ---
        if ch == "$":
            j = i + 1
            while j < n:
                if row[j] == "$":
                    break
                j += 1
            if j >= n:  # нет закрывающего
                buf.append(row[i:])
                break
            buf.append(row[i:j+1])
            i = j + 1
            continue

        # --- разделитель | или ^ ---
        if is_sep(ch):
            cells.append("".join(buf))
            buf = []
            i += 1
            continue

        # обычный символ
        buf.append(ch)
        i += 1

    # финальная ячейка
    cells.append("".join(buf))

    return cells


def read_table(lines):
    """Парсит таблицу в список строк-списков."""
    parsed = []
    for line in lines:
        line = line.rstrip("\n").strip()
        # строка таблицы должна начинаться с | или ^
        if not line or not (line[0] in "|^"):
            continue
        parsed.append(split_row(line.strip('|^')))  #  первый и последний убираем
    return parsed


def normalize_rect(table):
    """Делает прямоугольную форму, заполняя пустыми строками."""
    maxcols = max(len(r) for r in table)
    return [r + [""] * (maxcols - len(r)) for r in table]


def transpose(table):
    """Транспонирует прямоугольную матрицу."""
    rows = len(table)
    cols = len(table[0])
    return [[table[r][c] for r in range(rows)] for c in range(cols)]


def format_row(cells):
    """Формирует строку dokuwiki — всегда с | """
    return "|" + "|".join(cells) + "|"


def transpose_dokuwiki_table(text):
    lines = text.splitlines()
    
    table = read_table(lines)
    print(table, '\n\n')

    table = normalize_rect(table)
    ttable = transpose(table)
    return "\n".join(format_row(r) for r in ttable)


# ---------------------------
# Пример использования:

input_table = r"""
^ Метод ^Штраф ^Что решил^ Адаптивный?^ Selection consistency^ Решение^ Стадий^
|Ridge| не обнуляет к-ты. хорош при коррелированных X |$ |\beta|_2^2$ | нет | - |аналитическое| 1|
|LASSO | Простота, sparsity, быстрый LARS| $ |\beta|_1$ | нет | нет |Численное| 1|
|NNG | Адаптивное сжатие, selection consistency| $\sum_j d_j$| Да | да |Численное / частично аналитич.| 2 неудобный|
|Adaptive LASSO | Consistency, оракуловые свойства| $\sum_j w_j |\beta_j|$ |да| Да | | 2|
"""

print(transpose_dokuwiki_table(input_table))
