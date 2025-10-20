from fastapi import FastAPI
import asyncio
import logging

from contextlib import asynccontextmanager

from database import create_tables, delete_tables
from router import router as tasks_router
from logging_config import setup_logging
from migrations import DatabaseMigration


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Инициализация логирования
    logger = setup_logging()
    logger.info("🚀 Запуск Task Management API")
    
    # Очистка и создание таблиц
    await delete_tables()
    logger.info("🗑️ База данных очищена")
    
    await create_tables()
    logger.info("📊 Таблицы базы данных созданы")
    
    # Запуск миграций
    try:
        await DatabaseMigration.run_migrations()
        logger.info("🔄 Миграции выполнены успешно")
    except Exception as e:
        logger.error(f"❌ Ошибка при выполнении миграций: {e}")
    
    logger.info("✅ Приложение готово к работе")
    yield
    
    logger.info("🛑 Выключение приложения")


app = FastAPI(
    title="Task Management API",
    description="API для управления задачами с полным набором CRUD операций",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(tasks_router)