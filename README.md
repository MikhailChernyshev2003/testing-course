# Расширенный калькулятор

Расширенный калькулятор с математическими операциями, статистическими вычислениями, геометрическими расчетами и тригонометрическими функциями, написанный на Python.

## Функциональность

### Базовые операции
- Арифметические операции (+, -, *, /)
- Возведение в степень
- Извлечение квадратного корня

### Статистика
- Среднее, медиана, мода
- Стандартное отклонение, дисперсия
- Размах, процентили

### Геометрия
- Площади и периметры кругов, прямоугольников, треугольников
- Объемы и поверхности сфер
- Расстояния между точками

### Тригонометрия
- Синус, косинус, тангенс
- Арксинус, арккосинус, арктангенс
- Законы синусов и косинусов

### REST API
- HTTP-интерфейс для всех операций калькулятора
- История вычислений с сохранением в SQLite
- Статистика по истории вычислений

## Архитектура

```
┌─────────────────────────────────────────────────────────┐
│                    REST API (FastAPI)                    │
│              /api/add, /api/divide, /api/history        │
└─────────────────────────┬───────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────┐
│                 Service Layer                            │
│     CalculatorService, AdvancedCalculatorService        │
└────────────────┬────────────────────────┬───────────────┘
                 │                        │
┌────────────────▼────────┐  ┌────────────▼───────────────┐
│   Calculator Layer      │  │    Repository Layer        │
│ Calculator, Operations  │  │ CalculationRepository      │
│ Validators              │  │ CalculationRecord          │
└─────────────────────────┘  └────────────┬───────────────┘
                                          │
                             ┌────────────▼───────────────┐
                             │     Database (SQLite)      │
                             └────────────────────────────┘
```

## Установка

1. Клонируйте репозиторий:
```bash
git clone https://github.com/MikhailChernyshev2003/testing-course.git
cd testing-course
```

2. Установите зависимости:
```bash
pip install -r requirements.txt
```

## Использование

### Базовый калькулятор
```python
from src.calculator import Calculator

calc = Calculator()

result = calc.add(2, 3)        # 5.0
result = calc.subtract(10, 4)  # 6.0
result = calc.multiply(3, 7)   # 21.0
result = calc.divide(15, 3)    # 5.0
result = calc.power(2, 3)      # 8.0
result = calc.sqrt(9)          # 3.0
```

### REST API
```bash
# Запуск сервера
uvicorn src.api:app --reload

# Примеры запросов
curl -X POST "http://localhost:8000/api/add" \
     -H "Content-Type: application/json" \
     -d '{"a": 10, "b": 20}'

curl -X GET "http://localhost:8000/api/history"

curl -X GET "http://localhost:8000/api/stats"
```

### API Endpoints
| Метод | Endpoint | Описание |
|-------|----------|----------|
| POST | /api/add | Сложение |
| POST | /api/subtract | Вычитание |
| POST | /api/multiply | Умножение |
| POST | /api/divide | Деление |
| POST | /api/power | Возведение в степень |
| POST | /api/sqrt | Квадратный корень |
| POST | /api/statistics/mean | Среднее значение |
| POST | /api/statistics/median | Медиана |
| POST | /api/geometry/circle-area | Площадь круга |
| POST | /api/trigonometry/sin | Синус |
| GET | /api/history | История вычислений |
| GET | /api/stats | Статистика |

## Тестирование

### Запуск всех тестов
```bash
pytest
```

### Запуск с покрытием
```bash
pytest --cov=src
```

### Запуск только unit-тестов
```bash
pytest tests/test_calculator.py tests/test_operations.py tests/test_validators.py
```

### Запуск только интеграционных тестов
```bash
pytest tests/test_integration.py
```

## Результаты тестирования

- **Unit-тестов**: 11
- **Интеграционных тестов**: 32
- **Общее покрытие кода**: 68%
- **Статус**: Все тесты проходят успешно

## Структура проекта

```
testing-course/
├── src/
│   ├── __init__.py
│   ├── calculator.py
│   ├── operations.py
│   ├── validators.py
│   ├── statistics.py
│   ├── geometry.py
│   ├── trigonometry.py
│   ├── advanced_calculator.py
│   ├── database.py
│   ├── services.py
│   └── api.py
├── tests/
│   ├── test_calculator.py
│   ├── test_operations.py
│   ├── test_validators.py
│   └── test_integration.py
├── .github/workflows/
│   └── test.yml
├── requirements.txt
├── pytest.ini
└── README.md
```

## Автор

Чернышев Михаил Павлович
