from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TaskBase(BaseModel):
    """Базовая схема для задачи"""
    name: str = Field(..., min_length=1, max_length=100, description="Название задачи")
    description: Optional[str] = Field(None, max_length=500, description="Описание задачи")
    is_completed: bool = Field(False, description="Статус выполнения задачи")
    priority: int = Field(1, ge=1, le=5, description="Приоритет задачи (1-5, где 5 - высший)")
    category: Optional[str] = Field(None, max_length=50, description="Категория задачи")


class TaskCreate(TaskBase):
    """Схема для создания новой задачи"""
    pass


class TaskUpdate(BaseModel):
    """Схема для обновления задачи"""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="Название задачи")
    description: Optional[str] = Field(None, max_length=500, description="Описание задачи")
    is_completed: Optional[bool] = Field(None, description="Статус выполнения задачи")
    priority: Optional[int] = Field(None, ge=1, le=5, description="Приоритет задачи (1-5)")
    category: Optional[str] = Field(None, max_length=50, description="Категория задачи")


class Task(TaskBase):
    """Полная схема задачи с ID и временными метками"""
    id: int = Field(..., description="Уникальный идентификатор задачи")
    created_at: datetime = Field(..., description="Дата и время создания")
    updated_at: datetime = Field(..., description="Дата и время последнего обновления")

    class Config:
        from_attributes = True


class TaskResponse(BaseModel):
    """Схема ответа для операций с задачами"""
    success: bool = Field(..., description="Статус выполнения операции")
    message: str = Field(..., description="Сообщение о результате операции")
    data: Optional[Task] = Field(None, description="Данные задачи (если применимо)")


class TaskListResponse(BaseModel):
    """Схема ответа для списка задач"""
    success: bool = Field(..., description="Статус выполнения операции")
    count: int = Field(..., description="Количество задач в списке")
    data: list[Task] = Field(..., description="Список задач")