# Руководство по развертыванию ETL-пайплайна

## Предварительные требования

### Системные требования
- Python 3.8 или выше
- Минимум 4GB RAM
- 10GB свободного места на диске
- Доступ к интернету для установки зависимостей

### Программное обеспечение
- Git
- Python pip
- Apache Airflow 2.7+

## Пошаговое развертывание

### 1. Клонирование репозитория

```bash
git clone https://github.com/yourusername/building-an-etl-pipeline.git
cd building-an-etl-pipeline
```

### 2. Создание виртуального окружения

```bash
# Создание виртуального окружения
python -m venv venv

# Активация виртуального окружения
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Установка зависимостей

```bash
pip install -r requirements.txt
```

### 4. Настройка переменных окружения

```bash
# Копирование примера файла окружения
cp env.example .env

# Редактирование файла .env
# Откройте .env в текстовом редакторе и настройте параметры
```

### 5. Настройка Airflow

```bash
# Установка переменной окружения AIRFLOW_HOME
export AIRFLOW_HOME=$(pwd)/airflow

# Инициализация базы данных Airflow
airflow db init

# Создание пользователя администратора
airflow users create \
    --username admin \
    --firstname Admin \
    --lastname User \
    --role Admin \
    --email admin@example.com \
    --password admin

# Запуск веб-сервера Airflow
airflow webserver --port 8080

# В новом терминале запуск планировщика
airflow scheduler
```

### 6. Размещение DAG

```bash
# Создание папки для DAG
mkdir -p $AIRFLOW_HOME/dags

# Копирование DAG файла
cp Building_an_ETL_pipeline.py $AIRFLOW_HOME/dags/
```

### 7. Настройка подключений в Airflow

1. Откройте веб-интерфейс Airflow: http://localhost:8080
2. Перейдите в Admin -> Connections
3. Добавьте подключение к ClickHouse:
   - Connection Id: `clickhouse_default`
   - Connection Type: `HTTP`
   - Host: `https://clickhouse.lab.karpov.courses`
   - Login: `student`
   - Password: `dpo_python_2020`
   - Extra: `{"database": "simulator_20250620"}`

4. Добавьте подключение к тестовой базе:
   - Connection Id: `clickhouse_test`
   - Connection Type: `HTTP`
   - Host: `https://clickhouse.lab.karpov.courses`
   - Login: `student-rw`
   - Password: `656e2b0c9c`
   - Extra: `{"database": "test"}`

### 8. Активация DAG

1. В веб-интерфейсе Airflow перейдите в DAGs
2. Найдите DAG `aleksej_polozov_bel8894_my_dag`
3. Включите DAG (переключите тумблер)

## Проверка развертывания

### 1. Проверка подключения к ClickHouse

```python
import pandahouse as ph

connection = {
    'host': 'https://clickhouse.lab.karpov.courses',
    'database': 'simulator_20250620',
    'user': 'student',
    'password': 'dpo_python_2020'
}

# Тестовый запрос
query = "SELECT COUNT(*) FROM feed_actions LIMIT 1"
result = ph.read_clickhouse(query=query, connection=connection)
print(result)
```

### 2. Проверка выполнения DAG

1. В веб-интерфейсе Airflow перейдите к DAG
2. Запустите DAG вручную (кнопка "Play")
3. Проверьте логи выполнения каждой задачи

### 3. Проверка данных в ClickHouse

```sql
-- Проверка создания таблицы
SHOW TABLES FROM test;

-- Проверка данных
SELECT COUNT(*) FROM test.aleksej_polozov_bel8894_final_table;

-- Проверка структуры данных
SELECT * FROM test.aleksej_polozov_bel8894_final_table LIMIT 5;
```

## Настройка для продакшена

### 1. Использование Docker

Создайте `docker-compose.yml`:

```yaml
version: '3.8'
services:
  airflow:
    image: apache/airflow:2.7.1
    environment:
      - AIRFLOW__CORE__EXECUTOR=LocalExecutor
      - AIRFLOW__CORE__SQL_ALCHEMY_CONN=postgresql+psycopg2://airflow:airflow@postgres/airflow
    volumes:
      - ./dags:/opt/airflow/dags
      - ./logs:/opt/airflow/logs
    ports:
      - "8080:8080"
    depends_on:
      - postgres
    command: webserver

  scheduler:
    image: apache/airflow:2.7.1
    environment:
      - AIRFLOW__CORE__EXECUTOR=LocalExecutor
      - AIRFLOW__CORE__SQL_ALCHEMY_CONN=postgresql+psycopg2://airflow:airflow@postgres/airflow
    volumes:
      - ./dags:/opt/airflow/dags
      - ./logs:/opt/airflow/logs
    depends_on:
      - postgres
    command: scheduler

  postgres:
    image: postgres:13
    environment:
      - POSTGRES_USER=airflow
      - POSTGRES_PASSWORD=airflow
      - POSTGRES_DB=airflow
    volumes:
      - postgres-db-volume:/var/lib/postgresql/data

volumes:
  postgres-db-volume:
```

### 2. Настройка мониторинга

Добавьте в `requirements.txt`:
```
prometheus-client==0.17.1
```

### 3. Настройка логирования

Создайте `airflow.cfg` с настройками логирования:
```ini
[logging]
base_log_folder = /opt/airflow/logs
dag_processor_manager_log_location = /opt/airflow/logs/dag_processor_manager/dag_processor_manager.log
```

## Устранение неполадок

### Частые проблемы

1. **Ошибка подключения к ClickHouse**
   ```bash
   # Проверьте доступность сервера
   curl -I https://clickhouse.lab.karpov.courses
   ```

2. **Ошибки в DAG**
   ```bash
   # Проверьте синтаксис DAG
   python Building_an_ETL_pipeline.py
   ```

3. **Проблемы с Airflow**
   ```bash
   # Очистка базы данных Airflow
   airflow db reset
   airflow db init
   ```

### Логи и отладка

- Логи Airflow: `$AIRFLOW_HOME/logs/`
- Логи DAG: веб-интерфейс Airflow -> DAG -> Task Instance -> Log

## Резервное копирование

### Настройка автоматического резервного копирования

```bash
# Скрипт для резервного копирования
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backup/airflow_$DATE"

mkdir -p $BACKUP_DIR
cp -r $AIRFLOW_HOME/dags $BACKUP_DIR/
cp -r $AIRFLOW_HOME/logs $BACKUP_DIR/
```

## Обновление

### Обновление зависимостей

```bash
pip install --upgrade -r requirements.txt
```

### Обновление DAG

```bash
# Остановите планировщик Airflow
# Скопируйте новый DAG файл
# Перезапустите планировщик
``` 