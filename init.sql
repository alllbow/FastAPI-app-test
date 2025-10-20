-- Инициализация базы данных PostgreSQL
-- Этот файл выполняется при первом запуске PostgreSQL контейнера

-- Создание расширений
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- CREATE USER task_app_user WITH PASSWORD 'task_app_password';
-- GRANT ALL PRIVILEGES ON DATABASE task_management TO task_app_user;
