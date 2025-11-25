from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.models import Contact, Lead, Source, Operator
from app.schemas import ContactCreate, LeadCreate, OperatorStats, SourceStats
from app.services.leads import LeadService
from app.services.distribution import DistributionService

class ContactService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.lead_service = LeadService(db)
        self.distribution_service = DistributionService(db)
    
    async def create_contact(self, contact_data: ContactCreate) -> Contact:
        """Создать новое обращение с автоматическим распределением"""
        
        lead_create_data = LeadCreate(external_id=contact_data.lead_external_id)
        lead = await self.lead_service.get_or_create_lead(lead_create_data)
        
        selected_operator = await self.distribution_service.distribute_contact(contact_data.source_id)
        
        db_contact = Contact(
            lead_id=lead.id,
            source_id=contact_data.source_id,
            operator_id=selected_operator.id if selected_operator else None,
            message=contact_data.message,
            is_active=True
        )
        
        self.db.add(db_contact)
        await self.db.commit()
        await self.db.refresh(db_contact)
        return db_contact
    
    async def get_contacts(self, skip: int = 0, limit: int = 100) -> List[Contact]:
        """Получить список обращений с деталями"""
        result = await self.db.execute(
            select(Contact)
            .options(
                selectinload(Contact.lead),
                selectinload(Contact.source),
                selectinload(Contact.operator)
            )
            .offset(skip)
            .limit(limit)
            .order_by(Contact.created_at.desc())
        )
        return result.scalars().all()
    
    async def get_contact(self, contact_id: int) -> Optional[Contact]:
        """Получить обращение по ID"""
        result = await self.db.execute(
            select(Contact)
            .options(
                selectinload(Contact.lead),
                selectinload(Contact.source),
                selectinload(Contact.operator)
            )
            .where(Contact.id == contact_id)
        )
        return result.scalar_one_or_none()
    
    async def get_operator_statistics(self) -> List[OperatorStats]:
        """Получить статистику по операторам"""
        result = await self.db.execute(
            select(
                Operator.id,
                Operator.name,
                Operator.load_limit,
                func.count(Contact.id).label('total_contacts'),
                func.sum(func.case((Contact.is_active == True, 1), else_=0)).label('active_contacts')
            )
            .outerjoin(Contact, Operator.id == Contact.operator_id)
            .group_by(Operator.id, Operator.name, Operator.load_limit)
        )
        
        stats = []
        for row in result:
            active_contacts = int(row.active_contacts or 0)
            load_percentage = (active_contacts / row.load_limit * 100) if row.load_limit > 0 else 0
            
            stats.append(OperatorStats(
                operator_id=row.id,
                operator_name=row.name,
                total_contacts=int(row.total_contacts or 0),
                active_contacts=active_contacts,
                load_percentage=round(load_percentage, 2)
            ))
        
        return stats
    
    async def get_source_statistics(self) -> List[SourceStats]:
        """Получить статистику по источникам"""
        result = await self.db.execute(
            select(
                Source.id,
                Source.name,
                func.count(Contact.id).label('total_contacts'),
                func.sum(func.case((Contact.operator_id.isnot(None), 1), else_=0)).label('assigned_contacts'),
                func.sum(func.case((Contact.operator_id.is_(None), 1), else_=0)).label('unassigned_contacts')
            )
            .outerjoin(Contact, Source.id == Contact.source_id)
            .group_by(Source.id, Source.name)
        )
        
        stats = []
        for row in result:
            stats.append(SourceStats(
                source_id=row.id,
                source_name=row.name,
                total_contacts=int(row.total_contacts or 0),
                assigned_contacts=int(row.assigned_contacts or 0),
                unassigned_contacts=int(row.unassigned_contacts or 0)
            ))
        
        return stats