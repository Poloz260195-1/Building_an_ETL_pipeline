# Структура проекта ETL Pipeline

```
Building_an_ETL_pipeline/
├── 📁 .github/
│   └── 📁 workflows/
│       └── 📄 ci.yml                    # GitHub Actions CI/CD pipeline
├── 📁 Database/
│   └── 📄 New_Query_2025_08_02.csv     # Пример данных для анализа
├── 📁 docs/
│   └── 📄 README.md                     # Подробная документация
├── 📁 Graphics/
│   ├── 📄 1.png                        # Графики результатов анализа
│   └── 📄 2.png
├── 📁 scripts/
│   ├── 📄 run_tests.py                 # Скрипт для запуска тестов
│   └── 📄 setup_airflow.py             # Скрипт настройки Airflow
├── 📁 tests/
│   ├── 📄 __init__.py                  # Пакет тестов
│   └── 📄 test_etl_pipeline.py         # Модульные тесты
├── 📄 .gitignore                        # Исключения для Git
├── 📄 Building_an_ETL_pipeline.py      # Основной DAG файл
├── 📄 Building_an_ETL_pipeline_improved.py  # Улучшенная версия DAG
├── 📄 DEPLOYMENT.md                     # Руководство по развертыванию
├── 📄 LICENSE                           # MIT лицензия
├── 📄 Makefile                          # Команды для управления проектом
├── 📄 PROJECT_STRUCTURE.md              # Этот файл
├── 📄 README.md                         # Основная документация
├── 📄 env.example                       # Пример переменных окружения
├── 📄 requirements.txt                  # Зависимости проекта
└── 📄 setup.py                          # Настройка пакета
```

## Описание файлов и папок

### Основные файлы
- **Building_an_ETL_pipeline.py** - Оригинальный DAG файл
- **Building_an_ETL_pipeline_improved.py** - Улучшенная версия с лучшими практиками
- **README.md** - Основная документация проекта
- **requirements.txt** - Зависимости Python

### Конфигурация
- **.gitignore** - Исключения для Git репозитория
- **env.example** - Пример файла с переменными окружения
- **LICENSE** - MIT лицензия проекта
- **setup.py** - Конфигурация Python пакета

### Документация
- **docs/README.md** - Подробная техническая документация
- **DEPLOYMENT.md** - Руководство по развертыванию
- **PROJECT_STRUCTURE.md** - Описание структуры проекта

### Тестирование
- **tests/** - Папка с модульными тестами
- **scripts/run_tests.py** - Скрипт для запуска тестов

### Автоматизация
- **Makefile** - Команды для управления проектом
- **scripts/setup_airflow.py** - Скрипт настройки Airflow
- **.github/workflows/ci.yml** - GitHub Actions CI/CD

### Данные и результаты
- **Database/** - Примеры данных
- **Graphics/** - Графики и визуализации

## Команды для работы с проектом

### Установка и настройка
```bash
# Установка зависимостей
make install

# Настройка Airflow
make setup

# Быстрый старт
make quick-start
```

### Разработка
```bash
# Запуск тестов
make test

# Проверка кода
make lint

# Полная проверка
make test-full
```

### Очистка
```bash
# Очистка временных файлов
make clean
```

### Документация
```bash
# Генерация документации
make docs
```

## Статус проекта

- ✅ Основной ETL-пайплайн реализован
- ✅ Улучшенная версия с лучшими практиками
- ✅ Модульные тесты
- ✅ Документация
- ✅ CI/CD pipeline
- ✅ Скрипты автоматизации
- ✅ Структура для GitHub

## Следующие шаги

1. **Создание репозитория на GitHub**
2. **Настройка секретов в GitHub Actions**
3. **Добавление дополнительных тестов**
4. **Создание Docker контейнеров**
5. **Настройка мониторинга**
6. **Добавление метрик производительности** 