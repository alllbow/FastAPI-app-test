# 🗄️ Руководство по работе с базой данных

## Подключение к базе данных

### 1. Простой способ (через Python скрипт)

```bash
# Проверить структуру и данные
python check_db.py

# Выполнить пользовательский SQL запрос
python check_db.py "SELECT * FROM tasks WHERE priority = 5"
```

### 2. Асинхронный способ (через SQLAlchemy)

```bash
# Запустить асинхронный инспектор
python db_inspector.py
```

### 3. GUI приложение

```bash
# Запустить графический интерфейс
python db_viewer.py
```

### 4. Прямое подключение к SQLite

```bash
# Через командную строку SQLite
sqlite3 tasks.db

# В SQLite консоли:
.tables                    # Показать таблицы
.schema tasks             # Показать структуру таблицы
SELECT * FROM tasks;      # Показать все данные
.quit                     # Выйти
```

## Структура базы данных

### Таблица `tasks`

| Колонка | Тип | Описание |
|---------|-----|----------|
| `id` | INTEGER | Первичный ключ, автоинкремент |
| `name` | VARCHAR(100) | Название задачи (обязательное) |
| `description` | VARCHAR(500) | Описание задачи (необязательное) |
| `is_completed` | BOOLEAN | Статус выполнения (по умолчанию FALSE) |
| `priority` | INTEGER | Приоритет 1-5 (по умолчанию 1) |
| `category` | VARCHAR(50) | Категория задачи (необязательное) |
| `created_at` | DATETIME | Дата и время создания |
| `updated_at` | DATETIME | Дата и время последнего обновления |

### Индексы

- `idx_tasks_completed` - по полю `is_completed`
- `idx_tasks_priority` - по полю `priority`
- `idx_tasks_category` - по полю `category`
- `idx_tasks_created_at` - по полю `created_at`
- `idx_tasks_name` - по полю `name`

## Полезные SQL запросы

### Основные запросы

```sql
-- Все задачи
SELECT * FROM tasks ORDER BY created_at DESC;

-- Выполненные задачи
SELECT * FROM tasks WHERE is_completed = 1;

-- Невыполненные задачи
SELECT * FROM tasks WHERE is_completed = 0;

-- Задачи с высоким приоритетом
SELECT * FROM tasks WHERE priority >= 4 ORDER BY priority DESC;
```

### Статистика

```sql
-- Общая статистика
SELECT 
    COUNT(*) as total_tasks,
    SUM(CASE WHEN is_completed = 1 THEN 1 ELSE 0 END) as completed,
    SUM(CASE WHEN is_completed = 0 THEN 1 ELSE 0 END) as pending
FROM tasks;

-- Статистика по приоритетам
SELECT priority, COUNT(*) as count 
FROM tasks 
GROUP BY priority 
ORDER BY priority DESC;

-- Статистика по категориям
SELECT category, COUNT(*) as count 
FROM tasks 
WHERE category IS NOT NULL 
GROUP BY category 
ORDER BY count DESC;
```

### Поиск и фильтрация

```sql
-- Поиск по названию
SELECT * FROM tasks 
WHERE name LIKE '%FastAPI%';

-- Поиск по описанию
SELECT * FROM tasks 
WHERE description LIKE '%обучение%';

-- Задачи за сегодня
SELECT * FROM tasks 
WHERE DATE(created_at) = DATE('now');

-- Задачи за последнюю неделю
SELECT * FROM tasks 
WHERE created_at >= datetime('now', '-7 days');
```

### Аналитика

```sql
-- Задачи по дням
SELECT DATE(created_at) as date, COUNT(*) as count 
FROM tasks 
GROUP BY DATE(created_at) 
ORDER BY date DESC;

-- Средний приоритет по категориям
SELECT category, AVG(priority) as avg_priority 
FROM tasks 
WHERE category IS NOT NULL 
GROUP BY category;

-- Самые активные категории
SELECT category, COUNT(*) as count 
FROM tasks 
WHERE category IS NOT NULL 
GROUP BY category 
ORDER BY count DESC 
LIMIT 5;
```

## Резервное копирование

### Создание резервной копии

```bash
# Копирование файла базы данных
cp tasks.db tasks_backup_$(date +%Y%m%d_%H%M%S).db

# Экспорт в SQL
sqlite3 tasks.db .dump > tasks_backup.sql
```

### Восстановление из резервной копии

```bash
# Из файла базы данных
cp tasks_backup_20241020_150000.db tasks.db

# Из SQL дампа
sqlite3 tasks.db < tasks_backup.sql
```

## Мониторинг и отладка

### Проверка целостности

```sql
-- Проверка целостности базы данных
PRAGMA integrity_check;

-- Проверка внешних ключей
PRAGMA foreign_key_check;
```

### Информация о базе данных

```sql
-- Размер базы данных
SELECT page_count * page_size as size_bytes 
FROM pragma_page_count(), pragma_page_size();

-- Информация о таблицах
SELECT name, sql FROM sqlite_master WHERE type = 'table';

-- Информация об индексах
SELECT name, sql FROM sqlite_master WHERE type = 'index';
```

### Логирование

Логи операций с базой данных сохраняются в файлах:
- `logs/database_YYYYMMDD.log` - операции с БД
- `logs/app_YYYYMMDD.log` - общие логи приложения
- `logs/errors_YYYYMMDD.log` - ошибки

## Миграции

### Просмотр примененных миграций

```sql
SELECT * FROM migrations ORDER BY applied_at;
```

### Ручное выполнение миграций

```bash
python migrations.py
```

## Производительность

### Анализ запросов

```sql
-- Включить профилирование
PRAGMA profile;

-- Выполнить запрос
SELECT * FROM tasks WHERE priority = 5;

-- Посмотреть профиль
PRAGMA profile;
```

### Оптимизация

```sql
-- Анализ запросов
EXPLAIN QUERY PLAN SELECT * FROM tasks WHERE priority = 5;

-- Статистика по индексам
SELECT name, sql FROM sqlite_master WHERE type = 'index';
```

## Безопасность

### Очистка чувствительных данных

```sql
-- Удаление всех задач (осторожно!)
DELETE FROM tasks;

-- Удаление старых задач
DELETE FROM tasks WHERE created_at < datetime('now', '-30 days');
```

### Резервное копирование перед изменениями

```bash
# Всегда создавайте резервную копию перед массовыми изменениями
cp tasks.db tasks_backup_before_changes.db
```

## Примеры использования

### 1. Быстрая проверка данных

```bash
python check_db.py
```

### 2. Поиск задач по критериям

```bash
python check_db.py "SELECT name, priority FROM tasks WHERE priority >= 4"
```

### 3. Статистика по категориям

```bash
python check_db.py "SELECT category, COUNT(*) FROM tasks GROUP BY category"
```

### 4. Графический интерфейс

```bash
python db_viewer.py
```

## Устранение неполадок

### Проблема: База данных заблокирована

```bash
# Проверить процессы, использующие БД
lsof tasks.db

# Перезапустить приложение
```

### Проблема: Ошибки миграций

```bash
# Очистить таблицу миграций
sqlite3 tasks.db "DELETE FROM migrations;"

# Перезапустить приложение
```

### Проблема: Повреждение базы данных

```bash
# Проверить целостность
sqlite3 tasks.db "PRAGMA integrity_check;"

# Восстановить из резервной копии
cp tasks_backup.db tasks.db
```
