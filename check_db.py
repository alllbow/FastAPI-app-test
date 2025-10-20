"""
Простой скрипт для проверки базы данных SQLite
"""
import sqlite3
import os
from datetime import datetime


def check_database():
    """Проверяет базу данных SQLite"""
    db_path = "tasks.db"
    
    if not os.path.exists(db_path):
        print(f"❌ База данных {db_path} не найдена")
        return
    
    print(f"🔍 Проверка базы данных: {db_path}")
    print("=" * 50)
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print("📊 Структура таблицы 'tasks':")
        print("-" * 30)
        
        cursor.execute("PRAGMA table_info(tasks)")
        columns = cursor.fetchall()
        
        if not columns:
            print("❌ Таблица 'tasks' не найдена")
            return
        
        print(f"{'Колонка':<15} {'Тип':<15} {'Null':<8} {'Default':<10} {'PK'}")
        print("-" * 70)
        
        for col in columns:
            cid, name, type_, notnull, default, pk = col
            print(f"{name:<15} {type_:<15} {'NO' if notnull else 'YES':<8} {str(default) if default else 'NULL':<10} {'YES' if pk else 'NO'}")
        
        print()
        
        print("📋 Данные в таблице:")
        print("-" * 25)
        
        cursor.execute("SELECT * FROM tasks ORDER BY created_at DESC LIMIT 10")
        rows = cursor.fetchall()
        
        if not rows:
            print("📭 Таблица пуста")
        else:
            columns = [desc[0] for desc in cursor.description]
            
            header = " | ".join([f"{col:<12}" for col in columns])
            print(header)
            print("-" * len(header))
            
            for row in rows:
                row_str = " | ".join([f"{str(val):<12}" for val in row])
                print(row_str)
        
        print()
        
        # Статистика
        print("📈 Статистика:")
        print("-" * 15)
        
        cursor.execute("SELECT COUNT(*) FROM tasks")
        total = cursor.fetchone()[0]
        print(f"📊 Всего задач: {total}")
        
        cursor.execute("SELECT COUNT(*) FROM tasks WHERE is_completed = 1")
        completed = cursor.fetchone()[0]
        print(f"✅ Выполненных: {completed}")
        
        cursor.execute("SELECT COUNT(*) FROM tasks WHERE is_completed = 0")
        pending = cursor.fetchone()[0]
        print(f"⏳ Невыполненных: {pending}")
        
        # Статистика по приоритетам
        print("\n🎯 По приоритетам:")
        for priority in range(1, 6):
            cursor.execute(f"SELECT COUNT(*) FROM tasks WHERE priority = {priority}")
            count = cursor.fetchone()[0]
            print(f"   Приоритет {priority}: {count} задач")
        
        # Статистика по категориям
        print("\n📂 По категориям:")
        cursor.execute("SELECT category, COUNT(*) FROM tasks WHERE category IS NOT NULL GROUP BY category")
        categories = cursor.fetchall()
        
        if categories:
            for category, count in categories:
                print(f"   {category}: {count} задач")
        else:
            print("   Нет задач с категориями")
        
        print()
        
        # Показываем индексы
        print("🔍 Индексы:")
        print("-" * 10)
        
        cursor.execute("SELECT name, sql FROM sqlite_master WHERE type = 'index' AND tbl_name = 'tasks'")
        indexes = cursor.fetchall()
        
        if indexes:
            for name, sql in indexes:
                print(f"📌 {name}")
                if sql:
                    print(f"   SQL: {sql}")
        else:
            print("📭 Индексы не найдены")
        
        print()
        
        # Примеры запросов
        print("💡 Примеры запросов:")
        print("-" * 20)
        
        queries = [
            ("Задачи с высоким приоритетом", "SELECT name, priority, category FROM tasks WHERE priority >= 4 ORDER BY priority DESC"),
            ("Задачи по категориям", "SELECT category, COUNT(*) as count FROM tasks GROUP BY category ORDER BY count DESC"),
            ("Последние задачи", "SELECT name, created_at FROM tasks ORDER BY created_at DESC LIMIT 5"),
        ]
        
        for description, query in queries:
            print(f"\n🔍 {description}:")
            print(f"SQL: {query}")
            try:
                cursor.execute(query)
                results = cursor.fetchall()
                
                if results:
                    # Получаем названия колонок
                    columns = [desc[0] for desc in cursor.description]
                    
                    # Выводим заголовки
                    header = " | ".join([f"{col:<15}" for col in columns])
                    print(header)
                    print("-" * len(header))
                    
                    # Выводим данные
                    for row in results:
                        row_str = " | ".join([f"{str(val):<15}" for val in row])
                        print(row_str)
                else:
                    print("📭 Нет результатов")
            except Exception as e:
                print(f"❌ Ошибка: {e}")
        
        conn.close()
        print("\n✅ Проверка завершена")
        
    except Exception as e:
        print(f"❌ Ошибка при работе с базой данных: {e}")


def run_custom_query(query: str):
    """Выполняет пользовательский SQL запрос"""
    db_path = "tasks.db"
    
    if not os.path.exists(db_path):
        print(f"❌ База данных {db_path} не найдена")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print(f"🔍 Выполнение запроса: {query}")
        print("-" * 50)
        
        cursor.execute(query)
        results = cursor.fetchall()
        
        if results:
            # Получаем названия колонок
            columns = [desc[0] for desc in cursor.description]
            
            # Выводим заголовки
            header = " | ".join([f"{col:<15}" for col in columns])
            print(header)
            print("-" * len(header))
            
            # Выводим данные
            for row in results:
                row_str = " | ".join([f"{str(val):<15}" for val in row])
                print(row_str)
        else:
            print("📭 Запрос не вернул результатов")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Ошибка при выполнении запроса: {e}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        # Если передан SQL запрос как аргумент
        query = " ".join(sys.argv[1:])
        run_custom_query(query)
    else:
        # Обычная проверка базы данных
        check_database()
