import datetime
import matplotlib.pyplot as plt

# --- Константы периода ---
start_date = datetime.date(2025, 11, 15)
end_date   = datetime.date(2026, 3, 15)

# --- Текущая дата ---
today = datetime.date.today()

# --- Расчёт прогресса ---
total_days = (end_date - start_date).days
passed_days = (today - start_date).days
passed_days = max(0, min(passed_days, total_days))  # ограничиваем диапазон
progress = passed_days / total_days


# --- Графика ---
plt.figure(figsize=(8, 2.0))
plt.subplots_adjust(top=0.85, bottom=0.25) # отступы
plt.barh(0, 1, color="#dddddd")           # фон
plt.barh(0, progress, color="#4CAF50")    # прошедшая часть

plt.xlim(0, 1)
plt.yticks([])
plt.title(f"Прогресс периода: {progress * 100:.1f}%")

# --- Текст под графиком ---
plt.text(0.5, -0.3, 
         f"Осталось дней: {total_days - passed_days}",
         ha='center', va='center', fontsize=11, transform=plt.gca().transAxes)
plt.show()
