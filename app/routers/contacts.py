from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.schemas import ContactWithDetails, ContactCreate, OperatorStats, SourceStats
from app.services.contacts import ContactService

router = APIRouter()

@router.post("/", response_model=ContactWithDetails)
async def create_contact(
    contact: ContactCreate,
    db: AsyncSession = Depends(get_db)
):
    """Создать новое обращение с автоматическим распределением оператора"""
    service = ContactService(db)
    db_contact = await service.create_contact(contact)
    
    full_contact = await service.get_contact(db_contact.id)
    return full_contact

@router.get("/", response_model=List[ContactWithDetails])
async def get_contacts(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получить список обращений"""
    service = ContactService(db)
    return await service.get_contacts(skip=skip, limit=limit)

@router.get("/{contact_id}", response_model=ContactWithDetails)
async def get_contact(
    contact_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получить обращение по ID"""
    service = ContactService(db)
    contact = await service.get_contact(contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    return contact

@router.get("/statistics/operators", response_model=List[OperatorStats])
async def get_operator_statistics(
    db: AsyncSession = Depends(get_db)
):
    """Получить статистику распределения по операторам"""
    service = ContactService(db)
    return await service.get_operator_statistics()

@router.get("/statistics/sources", response_model=List[SourceStats])
async def get_source_statistics(
    db: AsyncSession = Depends(get_db)
):
    """Получить статистику распределения по источникам"""
    service = ContactService(db)
    return await service.get_source_statistics()