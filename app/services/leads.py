from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import Lead
from app.schemas import LeadCreate

class LeadService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_or_create_lead(self, lead_data: LeadCreate) -> Lead:
        """Найти или создать лида по external_id"""
        result = await self.db.execute(
            select(Lead).where(Lead.external_id == lead_data.external_id)
        )
        existing_lead = result.scalar_one_or_none()
        
        if existing_lead:
            return existing_lead
        
        db_lead = Lead(**lead_data.model_dump())
        self.db.add(db_lead)
        await self.db.commit()
        await self.db.refresh(db_lead)
        return db_lead
    
    async def get_leads(self, skip: int = 0, limit: int = 100) -> List[Lead]:
        """Получить список лидов с их обращениями"""
        result = await self.db.execute(
            select(Lead)
            .options(selectinload(Lead.contacts))
            .offset(skip)
            .limit(limit)
            .order_by(Lead.id)
        )
        return result.scalars().all()
    
    async def get_lead(self, lead_id: int) -> Optional[Lead]:
        """Получить лида по ID с обращениями"""
        result = await self.db.execute(
            select(Lead)
            .options(selectinload(Lead.contacts))
            .where(Lead.id == lead_id)
        )
        return result.scalar_one_or_none()
    
    async def get_lead_by_external_id(self, external_id: str) -> Optional[Lead]:
        """Получить лида по external_id"""
        result = await self.db.execute(
            select(Lead).where(Lead.external_id == external_id)
        )
        return result.scalar_one_or_none()