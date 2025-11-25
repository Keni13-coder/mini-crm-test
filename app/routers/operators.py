from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.schemas import Operator, OperatorCreate, OperatorUpdate
from app.services.operators import OperatorService

router = APIRouter()

@router.post("/", response_model=Operator)
async def create_operator(
    operator: OperatorCreate,
    db: AsyncSession = Depends(get_db)
):
    """Создать нового оператора"""
    service = OperatorService(db)
    return await service.create_operator(operator)

@router.get("/", response_model=List[Operator])
async def get_operators(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получить список операторов"""
    service = OperatorService(db)
    return await service.get_operators(skip=skip, limit=limit)

@router.get("/{operator_id}", response_model=Operator)
async def get_operator(
    operator_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получить оператора по ID"""
    service = OperatorService(db)
    operator = await service.get_operator(operator_id)
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    return operator

@router.put("/{operator_id}", response_model=Operator)
async def update_operator(
    operator_id: int,
    operator_update: OperatorUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Обновить оператора"""
    service = OperatorService(db)
    operator = await service.update_operator(operator_id, operator_update)
    if not operator:
        raise HTTPException(status_code=404, detail="Operator not found")
    return operator