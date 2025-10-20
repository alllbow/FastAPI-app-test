"""
Конфигурация логирования для Task Management API
"""
import logging
import sys
from datetime import datetime
from pathlib import Path


def setup_logging():
    """Настройка системы логирования"""
    
    # Создаем директорию для логов
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    # Настройка форматирования
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Настройка корневого логгера
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Очистка существующих обработчиков
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Консольный обработчик
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # Файловый обработчик для общих логов
    file_handler = logging.FileHandler(
        log_dir / f"app_{datetime.now().strftime('%Y%m%d')}.log",
        encoding='utf-8'
    )
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)
    
    # Файловый обработчик для ошибок
    error_handler = logging.FileHandler(
        log_dir / f"errors_{datetime.now().strftime('%Y%m%d')}.log",
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    root_logger.addHandler(error_handler)
    
    # Файловый обработчик для операций с базой данных
    db_handler = logging.FileHandler(
        log_dir / f"database_{datetime.now().strftime('%Y%m%d')}.log",
        encoding='utf-8'
    )
    db_handler.setLevel(logging.INFO)
    db_handler.setFormatter(formatter)
    
    db_logger = logging.getLogger('database')
    db_logger.addHandler(db_handler)
    db_logger.setLevel(logging.INFO)
    
    return root_logger


def log_database_operation(operation: str, table: str, record_id: int = None, details: str = ""):
    """Логирование операций с базой данных"""
    db_logger = logging.getLogger('database')
    
    log_message = f"DB_OP: {operation} | Table: {table}"
    if record_id:
        log_message += f" | ID: {record_id}"
    if details:
        log_message += f" | Details: {details}"
    
    db_logger.info(log_message)


def log_api_request(method: str, endpoint: str, status_code: int, user_agent: str = ""):
    """Логирование API запросов"""
    api_logger = logging.getLogger('api')
    
    log_message = f"API_REQ: {method} {endpoint} | Status: {status_code}"
    if user_agent:
        log_message += f" | User-Agent: {user_agent}"
    
    api_logger.info(log_message)


def log_security_event(event_type: str, details: str, ip_address: str = ""):
    """Логирование событий безопасности"""
    security_logger = logging.getLogger('security')
    
    log_message = f"SECURITY: {event_type} | Details: {details}"
    if ip_address:
        log_message += f" | IP: {ip_address}"
    
    security_logger.warning(log_message)


# Инициализация логирования при импорте модуля
setup_logging()
