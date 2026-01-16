# Расширенный калькулятор

Расширенный калькулятор с веб-интерфейсом, REST API, статистическими вычислениями, геометрическими расчетами и тригонометрическими функциями, написанный на Python.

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

### Веб-интерфейс
- Современный UI на HTML/CSS/JavaScript
- История вычислений
- Статистика использования

## Архитектура

```
┌─────────────────────────────────────────────────────────┐
│              Web UI (HTML/CSS/JavaScript)               │
│                    static/index.html                     │
└─────────────────────────┬───────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────┐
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

3. Установите браузеры для E2E тестов (опционально):
```bash
playwright install chromium
```

## Использование

### Запуск веб-приложения
```bash
uvicorn src.api:app --reload
```
Откройте http://localhost:8000 в браузере.

### API Endpoints
| Метод | Endpoint | Описание |
|-------|----------|----------|
| GET | / | Веб-интерфейс |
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

### Запуск только E2E тестов
```bash
pytest tests/test_e2e.py
```

## Результаты тестирования

| Тип тестов | Количество | Статус |
|------------|------------|--------|
| Unit-тесты | 11 | ✅ Passed |
| Интеграционные | 32 | ✅ Passed |
| E2E-тесты | 13 | ✅ Passed |
| **Всего** | **56** | **✅ All Passed** |

**Общее покрытие кода**: 71%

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
├── static/
│   └── index.html
├── tests/
│   ├── conftest.py
│   ├── test_calculator.py
│   ├── test_operations.py
│   ├── test_validators.py
│   ├── test_integration.py
│   └── test_e2e.py
├── .github/workflows/
│   └── test.yml
├── requirements.txt
├── pytest.ini
└── README.md
```

## Автор

Чернышев Михаил Павлович
