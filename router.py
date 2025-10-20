from typing import Annotated
from fastapi import APIRouter, HTTPException, status, Body, Path, Query
from repository import TaskRepository
from models import TaskCreate, TaskUpdate, Task, TaskResponse, TaskListResponse

router = APIRouter(
    prefix="/tasks",
    tags=["Задачи"],
)


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новую задачу",
    description="Создает новую задачу в системе. Возвращает созданную задачу с присвоенным ID и временными метками.",
    responses={
        201: {
            "description": "Задача успешно создана",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Задача успешно создана",
                        "data": {
                            "id": 1,
                            "name": "Новая задача",
                            "description": "Описание задачи",
                            "is_completed": False,
                            "created_at": "2024-01-01T12:00:00",
                            "updated_at": "2024-01-01T12:00:00"
                        }
                    }
                }
            }
        },
        422: {
            "description": "Ошибка валидации данных",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["body", "name"],
                                "msg": "field required",
                                "type": "value_error.missing"
                            }
                        ]
                    }
                }
            }
        }
    }
)
async def create_task(
    task: Annotated[
        TaskCreate, 
        Body(
            examples=[
                {
                    "name": "Изучить FastAPI",
                    "description": "Изучить основы FastAPI и создать тестовое приложение",
                    "is_completed": False,
                    "priority": 3,
                    "category": "Обучение"
                },
                {
                    "name": "Купить продукты",
                    "description": "Молоко, хлеб, яйца",
                    "is_completed": False,
                    "priority": 2,
                    "category": "Покупки"
                },
                {
                    "name": "Завершить проект",
                    "description": "Доделать финальные штрихи в проекте",
                    "is_completed": True,
                    "priority": 5,
                    "category": "Работа"
                }
            ]
        )
    ]
) -> TaskResponse:
    """Создать новую задачу"""
    try:
        created_task = await TaskRepository.create_task(task)
        return TaskResponse(
            success=True,
            message="Задача успешно создана",
            data=created_task
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при создании задачи: {str(e)}"
        )


@router.get(
    "",
    response_model=TaskListResponse,
    summary="Получить список всех задач",
    description="Возвращает список всех задач в системе, отсортированный по дате создания (новые сначала).",
    responses={
        200: {
            "description": "Список задач успешно получен",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "count": 2,
                        "data": [
                            {
                                "id": 1,
                                "name": "Задача 1",
                                "description": "Описание задачи 1",
                                "is_completed": False,
                                "created_at": "2024-01-01T12:00:00",
                                "updated_at": "2024-01-01T12:00:00"
                            },
                            {
                                "id": 2,
                                "name": "Задача 2",
                                "description": "Описание задачи 2",
                                "is_completed": True,
                                "created_at": "2024-01-01T11:00:00",
                                "updated_at": "2024-01-01T11:30:00"
                            }
                        ]
                    }
                }
            }
        }
    }
)
async def get_tasks(
    limit: Annotated[
        int | None, 
        Query(
            description="Максимальное количество задач для возврата",
            ge=1,
            le=100,
            example=10
        )
    ] = None,
    completed: Annotated[
        bool | None, 
        Query(
            description="Фильтр по статусу выполнения",
            example=False
        )
    ] = None,
    priority: Annotated[
        int | None, 
        Query(
            description="Фильтр по приоритету (1-5)",
            ge=1,
            le=5,
            example=3
        )
    ] = None,
    category: Annotated[
        str | None, 
        Query(
            description="Фильтр по категории",
            example="Работа"
        )
    ] = None,
    order_by: Annotated[
        str | None, 
        Query(
            description="Поле для сортировки",
            example="created_at"
        )
    ] = None,
    order_direction: Annotated[
        str | None, 
        Query(
            description="Направление сортировки (asc/desc)",
            example="desc"
        )
    ] = None
) -> TaskListResponse:
    """Получить список всех задач"""
    try:
        tasks = await TaskRepository.get_all_tasks(
            completed=completed,
            priority=priority,
            category=category,
            limit=limit,
            order_by=order_by or "created_at",
            order_direction=order_direction or "desc"
        )
        
        return TaskListResponse(
            success=True,
            count=len(tasks),
            data=tasks
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при получении списка задач: {str(e)}"
        )


@router.get(
    "/search",
    response_model=TaskListResponse,
    summary="Поиск задач",
    description="Поиск задач по названию и описанию",
    responses={
        200: {
            "description": "Результаты поиска",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "count": 2,
                        "data": [
                            {
                                "id": 1,
                                "name": "Изучить FastAPI",
                                "description": "Изучить основы FastAPI",
                                "is_completed": False,
                                "priority": 3,
                                "category": "Обучение",
                                "created_at": "2024-01-01T12:00:00",
                                "updated_at": "2024-01-01T12:00:00"
                            }
                        ]
                    }
                }
            }
        }
    }
)
async def search_tasks(
    q: Annotated[
        str, 
        Query(
            description="Поисковый запрос",
            min_length=1,
            example="FastAPI"
        )
    ]
) -> TaskListResponse:
    """Поиск задач по названию и описанию"""
    try:
        tasks = await TaskRepository.search_tasks(q)
        return TaskListResponse(
            success=True,
            count=len(tasks),
            data=tasks
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при поиске задач: {str(e)}"
        )


@router.get(
    "/statistics",
    summary="Статистика задач",
    description="Получить статистику по задачам",
    responses={
        200: {
            "description": "Статистика задач",
            "content": {
                "application/json": {
                    "example": {
                        "total_tasks": 10,
                        "completed_tasks": 3,
                        "pending_tasks": 7,
                        "completion_rate": 30.0,
                        "priority_distribution": {
                            "priority_1": 2,
                            "priority_2": 3,
                            "priority_3": 4,
                            "priority_4": 1,
                            "priority_5": 0
                        }
                    }
                }
            }
        }
    }
)
async def get_statistics():
    """Получить статистику по задачам"""
    try:
        stats = await TaskRepository.get_task_statistics()
        return {
            "success": True,
            "message": "Статистика получена",
            "data": stats
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при получении статистики: {str(e)}"
        )


@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Получить задачу по ID",
    description="Возвращает задачу по указанному ID. Если задача не найдена, возвращает ошибку 404.",
    responses={
        200: {
            "description": "Задача найдена",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Задача найдена",
                        "data": {
                            "id": 1,
                            "name": "Задача",
                            "description": "Описание задачи",
                            "is_completed": False,
                            "created_at": "2024-01-01T12:00:00",
                            "updated_at": "2024-01-01T12:00:00"
                        }
                    }
                }
            }
        },
        404: {
            "description": "Задача не найдена",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Задача с ID 999 не найдена"
                    }
                }
            }
        },
        422: {
            "description": "Некорректный ID задачи",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["path", "task_id"],
                                "msg": "ensure this value is greater than 0",
                                "type": "value_error.number.not_gt"
                            }
                        ]
                    }
                }
            }
        }
    }
)
async def get_task(
    task_id: Annotated[
        int, 
        Path(
            description="Уникальный идентификатор задачи",
            ge=1,
            example=1
        )
    ]
) -> TaskResponse:
    """Получить задачу по ID"""
    try:
        task = await TaskRepository.get_task_by_id(task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Задача с ID {task_id} не найдена"
            )
        return TaskResponse(
            success=True,
            message="Задача найдена",
            data=task
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при получении задачи: {str(e)}"
        )


@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Обновить задачу",
    description="Обновляет существующую задачу. Можно обновить любое поле (название, описание, статус выполнения).",
    responses={
        200: {
            "description": "Задача успешно обновлена",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Задача успешно обновлена",
                        "data": {
                            "id": 1,
                            "name": "Обновленная задача",
                            "description": "Новое описание",
                            "is_completed": True,
                            "created_at": "2024-01-01T12:00:00",
                            "updated_at": "2024-01-01T12:30:00"
                        }
                    }
                }
            }
        },
        404: {
            "description": "Задача не найдена",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Задача с ID 999 не найдена"
                    }
                }
            }
        },
        422: {
            "description": "Ошибка валидации данных",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["body", "name"],
                                "msg": "ensure this value has at most 100 characters",
                                "type": "value_error.str.max_length"
                            }
                        ]
                    }
                }
            }
        }
    }
)
async def update_task(
    task_id: Annotated[
        int, 
        Path(
            description="Уникальный идентификатор задачи для обновления",
            ge=1,
            example=1
        )
    ],
    task_update: Annotated[
        TaskUpdate, 
        Body(
            examples=[
                {
                    "name": "Обновленное название задачи",
                    "description": "Новое описание задачи",
                    "priority": 4
                },
                {
                    "is_completed": True,
                    "category": "Завершено"
                },
                {
                    "name": "Полностью обновленная задача",
                    "description": "Новое описание",
                    "is_completed": True,
                    "priority": 5,
                    "category": "Высокий приоритет"
                }
            ]
        )
    ]
) -> TaskResponse:
    """Обновить задачу"""
    try:
        updated_task = await TaskRepository.update_task(task_id, task_update)
        if not updated_task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Задача с ID {task_id} не найдена"
            )
        return TaskResponse(
            success=True,
            message="Задача успешно обновлена",
            data=updated_task
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при обновлении задачи: {str(e)}"
        )


@router.delete(
    "/{task_id}",
    response_model=TaskResponse,
    summary="Удалить задачу",
    description="Удаляет задачу по указанному ID. После удаления задача не может быть восстановлена.",
    responses={
        200: {
            "description": "Задача успешно удалена",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Задача успешно удалена",
                        "data": None
                    }
                }
            }
        },
        404: {
            "description": "Задача не найдена",
            "content": {
                "application/json": {
                    "example": {
                        "detail": "Задача с ID 999 не найдена"
                    }
                }
            }
        },
        422: {
            "description": "Некорректный ID задачи",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["path", "task_id"],
                                "msg": "ensure this value is greater than 0",
                                "type": "value_error.number.not_gt"
                            }
                        ]
                    }
                }
            }
        }
    }
)
async def delete_task(
    task_id: Annotated[
        int, 
        Path(
            description="Уникальный идентификатор задачи для удаления",
            ge=1,
            example=1
        )
    ]
) -> TaskResponse:
    """Удалить задачу"""
    try:
        deleted = await TaskRepository.delete_task(task_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Задача с ID {task_id} не найдена"
            )
        return TaskResponse(
            success=True,
            message="Задача успешно удалена",
            data=None
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Ошибка при удалении задачи: {str(e)}"
        )