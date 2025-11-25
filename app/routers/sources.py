from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db import get_db
from app.models import Source, OperatorSource
from app.schemas import Source as SourceSchema, SourceCreate, OperatorSourceAssign, OperatorSource as OperatorSourceSchema

router = APIRouter()

@router.post("/", response_model=SourceSchema)
async def create_source(
    source: SourceCreate,
    db: AsyncSession = Depends(get_db)
):
    """Создать новый источник"""
    db_source = Source(**source.model_dump())
    db.add(db_source)
    await db.commit()
    await db.refresh(db_source)
    return db_source

@router.get("/", response_model=List[SourceSchema])
async def get_sources(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получить список источников"""
    result = await db.execute(
        select(Source)
        .offset(skip)
        .limit(limit)
        .order_by(Source.id)
    )
    return result.scalars().all()

@router.get("/{source_id}", response_model=SourceSchema)
async def get_source(
    source_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получить источник по ID"""
    result = await db.execute(
        select(Source).where(Source.id == source_id)
    )
    source = result.scalar_one_or_none()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    return source

@router.post("/{source_id}/operators", response_model=List[OperatorSourceSchema])
async def assign_operators_to_source(
    source_id: int,
    assignment: OperatorSourceAssign,
    db: AsyncSession = Depends(get_db)
):
    """Назначить операторов источнику с весами"""
    
    result = await db.execute(
        select(Source).where(Source.id == source_id)
    )
    source = result.scalar_one_or_none()
    if not source:
        raise HTTPException(status_code=404, detail="Source not found")
    
    # Удаляем существующие назначения
    existing = await db.execute(
        select(OperatorSource).where(OperatorSource.source_id == source_id)
    )
    for op_source in existing.scalars().all():
        await db.delete(op_source)
    
    
    created_assignments = []
    for op_data in assignment.operators:
        db_assignment = OperatorSource(
            operator_id=op_data.operator_id,
            source_id=source_id,
            weight=op_data.weight
        )
        db.add(db_assignment)
        created_assignments.append(db_assignment)
    
    await db.commit()
    
    result = await db.execute(
        select(OperatorSource)
        .options(selectinload(OperatorSource.operator))
        .where(OperatorSource.source_id == source_id)
    )
    return result.scalars().all()

@router.get("/{source_id}/operators", response_model=List[OperatorSourceSchema])
async def get_source_operators(
    source_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получить операторов источника"""
    result = await db.execute(
        select(OperatorSource)
        .options(selectinload(OperatorSource.operator))
        .where(OperatorSource.source_id == source_id)
    )
    return result.scalars().all()