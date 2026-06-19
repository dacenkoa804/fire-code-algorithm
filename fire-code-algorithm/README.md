# Fire Code Algorithm

Реализация циклического кода Файра для обнаружения и исправления пакетных ошибок в канале связи.

## Описание
Проект включает в себя реализацию алгоритма помехоустойчивого кодирования (Код Файра) на языке Python.
- Арифметика многочленов над полем Галуа GF(2).
- Систематическое кодирование сообщений.
- Синдромное декодирование с коррекцией пакетных ошибок.

## Использование
```python
from fire_code import FireCode

# Инициализация кода (b=3, p(x) = x^4 + x + 1)
fire = FireCode(max_burst_length=3, poly_p=0b10011)

# Кодирование
original = 0b110101
encoded = fire.encode(original)

# Моделирование пакетной ошибки
received = fire.inject_burst_error(encoded, position=4, length=3)

# Декодирование и исправление ошибки
corrected = fire.decode(received)