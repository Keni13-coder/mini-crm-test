from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import Operator
from app.schemas import OperatorCreate, OperatorUpdate

class OperatorService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create_operator(self, operator_data: OperatorCreate) -> Operator:
        """Создать нового оператора"""
        db_operator = Operator(**operator_data.model_dump())
        self.db.add(db_operator)
        await self.db.commit()
        await self.db.refresh(db_operator)
        return db_operator
    
    async def get_operators(self, skip: int = 0, limit: int = 100) -> List[Operator]:
        """Получить список операторов"""
        result = await self.db.execute(
            select(Operator)
            .offset(skip)
            .limit(limit)
            .order_by(Operator.id)
        )
        return result.scalars().all()
    
    async def get_operator(self, operator_id: int) -> Optional[Operator]:
        """Получить оператора по ID"""
        result = await self.db.execute(
            select(Operator).where(Operator.id == operator_id)
        )
        return result.scalar_one_or_none()
    
    async def update_operator(self, operator_id: int, operator_data: OperatorUpdate) -> Optional[Operator]:
        """Обновить оператора"""
        db_operator = await self.get_operator(operator_id)
        if not db_operator:
            return None
        
        update_data = operator_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_operator, field, value)
        
        await self.db.commit()
        await self.db.refresh(db_operator)
        return db_operator