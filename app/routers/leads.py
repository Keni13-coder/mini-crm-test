from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db
from app.schemas import Lead
from app.services.leads import LeadService

router = APIRouter()

@router.get("/", response_model=List[Lead])
async def get_leads(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """Получить список лидов с их обращениями"""
    service = LeadService(db)
    return await service.get_leads(skip=skip, limit=limit)

@router.get("/{lead_id}", response_model=Lead)
async def get_lead(
    lead_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Получить лида по ID"""
    service = LeadService(db)
    lead = await service.get_lead(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead

@router.get("/external/{external_id}", response_model=Lead)
async def get_lead_by_external_id(
    external_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Получить лида по external_id"""
    service = LeadService(db)
    lead = await service.get_lead_by_external_id(external_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead