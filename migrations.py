"""
Система миграций базы данных для Task Management API
"""
import asyncio
from datetime import datetime
from sqlalchemy import text
from database import engine, Model


class DatabaseMigration:
    """Класс для управления миграциями базы данных"""
    
    @staticmethod
    async def create_migrations_table():
        """Создает таблицу для отслеживания миграций"""
        async with engine.begin() as conn:
            await conn.execute(text("""
                CREATE TABLE IF NOT EXISTS migrations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    version VARCHAR(50) NOT NULL UNIQUE,
                    description TEXT,
                    applied_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """))

    @staticmethod
    async def get_applied_migrations():
        """Получает список примененных миграций"""
        await DatabaseMigration.create_migrations_table()
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT version FROM migrations ORDER BY applied_at"))
            return [row[0] for row in result.fetchall()]

    @staticmethod
    async def apply_migration(version: str, description: str, sql: str):
        """Применяет миграцию"""
        applied_migrations = await DatabaseMigration.get_applied_migrations()
        
        if version in applied_migrations:
            print(f"Миграция {version} уже применена")
            return
        
        try:
            async with engine.begin() as conn:
                # Выполняем SQL миграции
                await conn.execute(text(sql))
                
                # Записываем информацию о миграции
                await conn.execute(text("""
                    INSERT INTO migrations (version, description, applied_at)
                    VALUES (:version, :description, :applied_at)
                """), {
                    "version": version,
                    "description": description,
                    "applied_at": datetime.utcnow()
                })
                
            print(f"✅ Миграция {version} успешно применена: {description}")
            
        except Exception as e:
            print(f"❌ Ошибка при применении миграции {version}: {e}")
            raise

    @staticmethod
    async def run_migrations():
        """Запускает все миграции"""
        print("🔄 Запуск миграций базы данных...")
        
        # Миграция 1: Добавление полей priority и category (с проверкой существования)
        try:
            await DatabaseMigration.apply_migration(
                version="001_add_priority_category",
                description="Добавление полей priority и category в таблицу tasks",
                sql="""
                    ALTER TABLE tasks ADD COLUMN priority INTEGER DEFAULT 1;
                    ALTER TABLE tasks ADD COLUMN category VARCHAR(50);
                """
            )
        except Exception as e:
            if "duplicate column name" in str(e):
                print("ℹ️ Поля priority и category уже существуют, пропускаем миграцию")
            else:
                raise
        
        # Миграция 2: Создание индексов (по одному)
        indexes = [
            ("idx_tasks_completed", "CREATE INDEX IF NOT EXISTS idx_tasks_completed ON tasks(is_completed)"),
            ("idx_tasks_priority", "CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority)"),
            ("idx_tasks_category", "CREATE INDEX IF NOT EXISTS idx_tasks_category ON tasks(category)"),
            ("idx_tasks_created_at", "CREATE INDEX IF NOT EXISTS idx_tasks_created_at ON tasks(created_at)"),
            ("idx_tasks_name", "CREATE INDEX IF NOT EXISTS idx_tasks_name ON tasks(name)")
        ]
        
        for index_name, sql in indexes:
            try:
                await DatabaseMigration.apply_migration(
                    version=f"002_create_{index_name}",
                    description=f"Создание индекса {index_name}",
                    sql=sql
                )
            except Exception as e:
                if "already exists" in str(e):
                    print(f"ℹ️ Индекс {index_name} уже существует, пропускаем")
                else:
                    raise
        
        print("✅ Все миграции выполнены успешно!")

    @staticmethod
    async def backup_database():
        """Создает резервную копию базы данных"""
        import shutil
        from datetime import datetime
        
        backup_filename = f"tasks_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
        
        try:
            shutil.copy2("tasks.db", backup_filename)
            print(f"✅ Резервная копия создана: {backup_filename}")
            return backup_filename
        except Exception as e:
            print(f"❌ Ошибка при создании резервной копии: {e}")
            return None

    @staticmethod
    async def restore_database(backup_filename: str):
        """Восстанавливает базу данных из резервной копии"""
        import shutil
        
        try:
            shutil.copy2(backup_filename, "tasks.db")
            print(f"✅ База данных восстановлена из: {backup_filename}")
            return True
        except Exception as e:
            print(f"❌ Ошибка при восстановлении базы данных: {e}")
            return False


async def main():
    """Основная функция для запуска миграций"""
    await DatabaseMigration.run_migrations()


if __name__ == "__main__":
    asyncio.run(main())
