"""
Скрипт для подключения к базе данных и проверки данных
"""
import asyncio
import sqlite3
from datetime import datetime
from database import engine, TaskOrm
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import create_async_engine


class DatabaseInspector:
    """Класс для инспекции базы данных"""
    
    def __init__(self, db_path: str = "tasks.db"):
        self.db_path = db_path
        self.engine = create_async_engine(f"sqlite+aiosqlite:///{db_path}")
    
    async def connect_and_inspect(self):
        """Подключение и инспекция базы данных"""
        print("🔍 Подключение к базе данных...")
        print(f"📁 Путь к БД: {self.db_path}")
        print("=" * 50)
        
        try:
            async with self.engine.begin() as conn:
                # Проверяем структуру таблицы
                await self.inspect_table_structure(conn)
                
                # Показываем данные
                await self.show_table_data(conn)
                
                # Показываем статистику
                await self.show_statistics(conn)
                
                # Показываем индексы
                await self.show_indexes(conn)
                
        except Exception as e:
            print(f"❌ Ошибка при подключении к БД: {e}")
    
    async def inspect_table_structure(self, conn):
        """Проверяем структуру таблицы tasks"""
        print("📊 Структура таблицы 'tasks':")
        print("-" * 30)
        
        try:
            # Получаем информацию о колонках
            result = await conn.execute(text("PRAGMA table_info(tasks)"))
            columns = result.fetchall()
            
            if not columns:
                print("❌ Таблица 'tasks' не найдена")
                return
            
            print(f"{'Колонка':<15} {'Тип':<15} {'Null':<8} {'Default':<10} {'PK'}")
            print("-" * 70)
            
            for col in columns:
                cid, name, type_, notnull, default, pk = col
                print(f"{name:<15} {type_:<15} {'NO' if notnull else 'YES':<8} {str(default) if default else 'NULL':<10} {'YES' if pk else 'NO'}")
            
            print()
            
        except Exception as e:
            print(f"❌ Ошибка при получении структуры таблицы: {e}")
    
    async def show_table_data(self, conn):
        """Показываем данные из таблицы"""
        print("📋 Данные в таблице 'tasks':")
        print("-" * 30)
        
        try:
            result = await conn.execute(text("SELECT * FROM tasks ORDER BY created_at DESC LIMIT 10"))
            rows = result.fetchall()
            
            if not rows:
                print("📭 Таблица пуста")
                return
            
            # Получаем названия колонок
            columns = [desc[0] for desc in result.keys()]
            
            # Выводим заголовки
            header = " | ".join([f"{col:<12}" for col in columns])
            print(header)
            print("-" * len(header))
            
            # Выводим данные
            for row in rows:
                row_str = " | ".join([f"{str(val):<12}" for val in row])
                print(row_str)
            
            print()
            
        except Exception as e:
            print(f"❌ Ошибка при получении данных: {e}")
    
    async def show_statistics(self, conn):
        """Показываем статистику"""
        print("📈 Статистика:")
        print("-" * 20)
        
        try:
            # Общее количество записей
            result = await conn.execute(text("SELECT COUNT(*) FROM tasks"))
            total = result.scalar()
            print(f"📊 Всего задач: {total}")
            
            # Выполненные задачи
            result = await conn.execute(text("SELECT COUNT(*) FROM tasks WHERE is_completed = 1"))
            completed = result.scalar()
            print(f"✅ Выполненных: {completed}")
            
            # Невыполненные задачи
            result = await conn.execute(text("SELECT COUNT(*) FROM tasks WHERE is_completed = 0"))
            pending = result.scalar()
            print(f"⏳ Невыполненных: {pending}")
            
            # Статистика по приоритетам
            print("\n🎯 По приоритетам:")
            for priority in range(1, 6):
                result = await conn.execute(text(f"SELECT COUNT(*) FROM tasks WHERE priority = {priority}"))
                count = result.scalar()
                print(f"   Приоритет {priority}: {count} задач")
            
            # Статистика по категориям
            print("\n📂 По категориям:")
            result = await conn.execute(text("SELECT category, COUNT(*) FROM tasks WHERE category IS NOT NULL GROUP BY category"))
            categories = result.fetchall()
            
            if categories:
                for category, count in categories:
                    print(f"   {category}: {count} задач")
            else:
                print("   Нет задач с категориями")
            
            print()
            
        except Exception as e:
            print(f"❌ Ошибка при получении статистики: {e}")
    
    async def show_indexes(self, conn):
        """Показываем индексы"""
        print("🔍 Индексы:")
        print("-" * 15)
        
        try:
            result = await conn.execute(text("SELECT name, sql FROM sqlite_master WHERE type = 'index' AND tbl_name = 'tasks'"))
            indexes = result.fetchall()
            
            if indexes:
                for name, sql in indexes:
                    print(f"📌 {name}")
                    if sql:
                        print(f"   SQL: {sql}")
            else:
                print("📭 Индексы не найдены")
            
            print()
            
        except Exception as e:
            print(f"❌ Ошибка при получении индексов: {e}")
    
    async def run_custom_query(self, query: str):
        """Выполняет пользовательский SQL запрос"""
        print(f"🔍 Выполнение запроса: {query}")
        print("-" * 50)
        
        try:
            async with self.engine.begin() as conn:
                result = await conn.execute(text(query))
                rows = result.fetchall()
                
                if rows:
                    # Получаем названия колонок
                    columns = [desc[0] for desc in result.keys()]
                    
                    # Выводим заголовки
                    header = " | ".join([f"{col:<15}" for col in columns])
                    print(header)
                    print("-" * len(header))
                    
                    # Выводим данные
                    for row in rows:
                        row_str = " | ".join([f"{str(val):<15}" for val in row])
                        print(row_str)
                else:
                    print("📭 Запрос не вернул результатов")
                
                print()
                
        except Exception as e:
            print(f"❌ Ошибка при выполнении запроса: {e}")


async def main():
    """Основная функция"""
    inspector = DatabaseInspector()
    
    print("🚀 Инспектор базы данных Task Management API")
    print("=" * 50)
    
    # Основная инспекция
    await inspector.connect_and_inspect()
    
    # Примеры пользовательских запросов
    print("💡 Примеры запросов:")
    print("-" * 20)
    
    queries = [
        "SELECT name, priority, category, is_completed FROM tasks ORDER BY priority DESC",
        "SELECT category, COUNT(*) as count FROM tasks GROUP BY category",
        "SELECT DATE(created_at) as date, COUNT(*) as tasks_count FROM tasks GROUP BY DATE(created_at)",
    ]
    
    for query in queries:
        await inspector.run_custom_query(query)


if __name__ == "__main__":
    asyncio.run(main())
