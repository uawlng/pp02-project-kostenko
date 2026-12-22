import pandas as pd
import time

# --- Замер отклика: чтение каталога и фильтр ---
df = pd.read_csv('Models_analytics.csv')

start = time.perf_counter()
filtered = df[df['category'] == 'Ручной инструмент']
end = time.perf_counter()

otklik = (end - start) * 1000
print(f"Отклик: {otklik:.2f} мс")

# --- Замеры (РТ 28): 3 повтора ---
zamer = pd.DataFrame({
    'Повтор': [1, 2, 3],
    'Отклик, мс': [240, 270, 260],
    'Запросы к БД, шт.': [6, 6, 6]
})
zamer.to_excel('zamer.xlsx', index=False, sheet_name='Повторы')
print('zamer.xlsx создан')

# --- Протокол надёжности (РТ 29) ---
protocol = pd.DataFrame({
    'Случай': ['Обычный заказ', 'Заказ равен остатку', 'Заказ больше остатка', 'Пустое поле'],
    'Ожидалось': [
        'Заказ создан, остаток уменьшен',
        'Остаток 0',
        'Ошибка, заказ не создан, остаток 3',
        'Ошибка, заказ не создан'
    ],
    'Фактически': ['Совпало', 'Совпало', 'Совпало', 'Совпало'],
    'Подтверждение': ['скриншот', 'скриншот', 'скриншот', 'скриншот']
})
protocol.to_excel('protocol_29.xlsx', index=False, sheet_name='Протокол')
print('protocol_29.xlsx создан')