from sqlalchemy import select, update, delete, and_, or_, desc, asc
from sqlalchemy.orm import selectinload
from typing import Optional, List
import logging

from database import new_session, TaskOrm
from models import TaskCreate, TaskUpdate, Task
from logging_config import log_database_operation

logger = logging.getLogger(__name__)


class TaskRepository:
    @classmethod
    async def create_task(cls, data: TaskCreate) -> Task:
        """Создать новую задачу"""
        try:
            async with new_session() as session:
                task_dict = data.model_dump()
                task = TaskOrm(**task_dict)
                session.add(task)
                await session.flush()
                await session.commit()
                await session.refresh(task)
                
                log_database_operation("CREATE", "tasks", task.id, f"Name: {task.name}")
                logger.info(f"Создана новая задача: ID={task.id}, Name={task.name}")
                
                return Task.model_validate(task)
        except Exception as e:
            logger.error(f"Ошибка при создании задачи: {e}")
            raise

    @classmethod
    async def get_all_tasks(cls, 
                          completed: Optional[bool] = None,
                          priority: Optional[int] = None,
                          category: Optional[str] = None,
                          limit: Optional[int] = None,
                          order_by: str = "created_at",
                          order_direction: str = "desc") -> List[Task]:
        """Получить все задачи с фильтрацией и сортировкой"""
        try:
            async with new_session() as session:
                query = select(TaskOrm)
                
                # Применяем фильтры
                filters = []
                if completed is not None:
                    filters.append(TaskOrm.is_completed == completed)
                if priority is not None:
                    filters.append(TaskOrm.priority == priority)
                if category is not None:
                    filters.append(TaskOrm.category == category)
                
                if filters:
                    query = query.where(and_(*filters))
                
                # Применяем сортировку
                order_column = getattr(TaskOrm, order_by, TaskOrm.created_at)
                if order_direction.lower() == "desc":
                    query = query.order_by(desc(order_column))
                else:
                    query = query.order_by(asc(order_column))
                
                # Применяем лимит
                if limit:
                    query = query.limit(limit)
                
                result = await session.execute(query)
                task_models = result.scalars().all()
                
                log_database_operation("SELECT", "tasks", None, f"Filters: completed={completed}, priority={priority}, category={category}")
                logger.info(f"Получено {len(task_models)} задач")
                
                return [Task.model_validate(task) for task in task_models]
        except Exception as e:
            logger.error(f"Ошибка при получении задач: {e}")
            raise

    @classmethod
    async def get_task_by_id(cls, task_id: int) -> Task | None:
        """Получить задачу по ID"""
        try:
            async with new_session() as session:
                query = select(TaskOrm).where(TaskOrm.id == task_id)
                result = await session.execute(query)
                task = result.scalar_one_or_none()
                
                if task:
                    log_database_operation("SELECT", "tasks", task_id, f"Name: {task.name}")
                    logger.info(f"Получена задача: ID={task_id}, Name={task.name}")
                    return Task.model_validate(task)
                else:
                    logger.warning(f"Задача с ID={task_id} не найдена")
                    return None
        except Exception as e:
            logger.error(f"Ошибка при получении задачи ID={task_id}: {e}")
            raise

    @classmethod
    async def update_task(cls, task_id: int, data: TaskUpdate) -> Task | None:
        """Обновить задачу"""
        try:
            async with new_session() as session:
                # Получаем задачу
                query = select(TaskOrm).where(TaskOrm.id == task_id)
                result = await session.execute(query)
                task = result.scalar_one_or_none()
                
                if not task:
                    logger.warning(f"Попытка обновить несуществующую задачу ID={task_id}")
                    return None
                
                # Обновляем только переданные поля
                update_data = data.model_dump(exclude_unset=True)
                if update_data:
                    for field, value in update_data.items():
                        setattr(task, field, value)
                    
                    await session.commit()
                    await session.refresh(task)
                    
                    log_database_operation("UPDATE", "tasks", task_id, f"Updated fields: {list(update_data.keys())}")
                    logger.info(f"Обновлена задача: ID={task_id}, Fields: {list(update_data.keys())}")
                
                return Task.model_validate(task)
        except Exception as e:
            logger.error(f"Ошибка при обновлении задачи ID={task_id}: {e}")
            raise

    @classmethod
    async def delete_task(cls, task_id: int) -> bool:
        """Удалить задачу"""
        try:
            async with new_session() as session:
                # Сначала получаем информацию о задаче для логирования
                select_query = select(TaskOrm).where(TaskOrm.id == task_id)
                result = await session.execute(select_query)
                task = result.scalar_one_or_none()
                
                if not task:
                    logger.warning(f"Попытка удалить несуществующую задачу ID={task_id}")
                    return False
                
                # Удаляем задачу
                delete_query = delete(TaskOrm).where(TaskOrm.id == task_id)
                result = await session.execute(delete_query)
                await session.commit()
                
                if result.rowcount > 0:
                    log_database_operation("DELETE", "tasks", task_id, f"Name: {task.name}")
                    logger.info(f"Удалена задача: ID={task_id}, Name={task.name}")
                    return True
                else:
                    logger.warning(f"Не удалось удалить задачу ID={task_id}")
                    return False
        except Exception as e:
            logger.error(f"Ошибка при удалении задачи ID={task_id}: {e}")
            raise

    @classmethod
    async def get_tasks_by_category(cls, category: str) -> List[Task]:
        """Получить задачи по категории"""
        return await cls.get_all_tasks(category=category)

    @classmethod
    async def get_tasks_by_priority(cls, priority: int) -> List[Task]:
        """Получить задачи по приоритету"""
        return await cls.get_all_tasks(priority=priority)

    @classmethod
    async def get_completed_tasks(cls) -> List[Task]:
        """Получить выполненные задачи"""
        return await cls.get_all_tasks(completed=True)

    @classmethod
    async def get_pending_tasks(cls) -> List[Task]:
        """Получить невыполненные задачи"""
        return await cls.get_all_tasks(completed=False)

    @classmethod
    async def get_task_statistics(cls) -> dict:
        """Получить статистику по задачам"""
        try:
            async with new_session() as session:
                # Общее количество задач
                total_query = select(TaskOrm)
                total_result = await session.execute(total_query)
                total_tasks = len(total_result.scalars().all())
                
                # Выполненные задачи
                completed_query = select(TaskOrm).where(TaskOrm.is_completed == True)
                completed_result = await session.execute(completed_query)
                completed_tasks = len(completed_result.scalars().all())
                
                # Невыполненные задачи
                pending_tasks = total_tasks - completed_tasks
                
                # Статистика по приоритетам
                priority_stats = {}
                for priority in range(1, 6):
                    priority_query = select(TaskOrm).where(TaskOrm.priority == priority)
                    priority_result = await session.execute(priority_query)
                    priority_stats[f"priority_{priority}"] = len(priority_result.scalars().all())
                
                stats = {
                    "total_tasks": total_tasks,
                    "completed_tasks": completed_tasks,
                    "pending_tasks": pending_tasks,
                    "completion_rate": round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 2),
                    "priority_distribution": priority_stats
                }
                
                logger.info(f"Получена статистика: {stats}")
                return stats
                
        except Exception as e:
            logger.error(f"Ошибка при получении статистики: {e}")
            raise

    @classmethod
    async def search_tasks(cls, search_term: str) -> List[Task]:
        """Поиск задач по названию и описанию"""
        try:
            async with new_session() as session:
                query = select(TaskOrm).where(
                    or_(
                        TaskOrm.name.ilike(f"%{search_term}%"),
                        TaskOrm.description.ilike(f"%{search_term}%")
                    )
                ).order_by(desc(TaskOrm.created_at))
                
                result = await session.execute(query)
                task_models = result.scalars().all()
                
                log_database_operation("SEARCH", "tasks", None, f"Search term: {search_term}")
                logger.info(f"Найдено {len(task_models)} задач по запросу: {search_term}")
                
                return [Task.model_validate(task) for task in task_models]
        except Exception as e:
            logger.error(f"Ошибка при поиске задач: {e}")
            raise