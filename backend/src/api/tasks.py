"""
Tasks API endpoints for CRUD operations.

This module provides:
- GET /users/{user_id}/tasks - List all tasks for a user
- POST /users/{user_id}/tasks - Create a new task
- PATCH /users/{user_id}/tasks/{task_id} - Update a task
- DELETE /users/{user_id}/tasks/{task_id} - Delete a task
"""

from uuid import UUID
from typing import List
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends, status
from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.models.task import Task, TaskCreate, TaskRead, TaskUpdate
from backend.src.config import get_session

router = APIRouter()


@router.get("", response_model=List[TaskRead])
async def list_tasks(
    user_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    """
    List all tasks for a specific user.

    Args:
        user_id: UUID of the user whose tasks to retrieve
        session: Database session (injected)

    Returns:
        List of tasks belonging to the user
    """
    statement = select(Task).where(Task.user_id == user_id).order_by(Task.created_at.desc())
    result = await session.execute(statement)
    tasks = result.scalars().all()
    return tasks


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    user_id: UUID,
    task_data: TaskCreate,
    session: AsyncSession = Depends(get_session)
):
    """
    Create a new task for a user.

    Args:
        user_id: UUID of the user creating the task
        task_data: Task creation data (title, description)
        session: Database session (injected)

    Returns:
        The created task
    """
    task = Task(
        **task_data.model_dump(),
        user_id=user_id
    )
    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


@router.get("/{task_id}", response_model=TaskRead)
async def get_task(
    user_id: UUID,
    task_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    """
    Get a specific task by ID.

    Args:
        user_id: UUID of the user
        task_id: UUID of the task to retrieve
        session: Database session (injected)

    Returns:
        The task if found

    Raises:
        HTTPException: 404 if task not found or doesn't belong to user
    """
    statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    result = await session.execute(statement)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


@router.patch("/{task_id}", response_model=TaskRead)
async def update_task(
    user_id: UUID,
    task_id: UUID,
    task_data: TaskUpdate,
    session: AsyncSession = Depends(get_session)
):
    """
    Update a task.

    Args:
        user_id: UUID of the user
        task_id: UUID of the task to update
        task_data: Fields to update (title, description, completed)
        session: Database session (injected)

    Returns:
        The updated task

    Raises:
        HTTPException: 404 if task not found or doesn't belong to user
    """
    statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    result = await session.execute(statement)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Update only provided fields
    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    task.updated_at = datetime.utcnow()

    session.add(task)
    await session.commit()
    await session.refresh(task)
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    user_id: UUID,
    task_id: UUID,
    session: AsyncSession = Depends(get_session)
):
    """
    Delete a task.

    Args:
        user_id: UUID of the user
        task_id: UUID of the task to delete
        session: Database session (injected)

    Raises:
        HTTPException: 404 if task not found or doesn't belong to user
    """
    statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    result = await session.execute(statement)
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    await session.delete(task)
    await session.commit()
    return None
