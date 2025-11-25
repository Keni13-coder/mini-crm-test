import random
from typing import Optional, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import Operator, Source, OperatorSource
from app.utils.load_count import get_operator_current_load

class DistributionService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_available_operators(self, source_id: int) -> List[Tuple[Operator, float]]:
        """Получить доступных операторов для источника с их весами"""
        
        result = await self.db.execute(
            select(OperatorSource)
            .options(selectinload(OperatorSource.operator))
            .where(OperatorSource.source_id == source_id)
        )
        operator_sources = result.scalars().all()
        
        available_operators = []
        
        for op_source in operator_sources:
            operator = op_source.operator
            
            if not operator.active:
                continue
            
            current_load = await get_operator_current_load(self.db, operator.id)
            if current_load >= operator.load_limit:
                continue
            
            available_operators.append((operator, op_source.weight))
        
        return available_operators
    
    async def select_operator_by_weight(self, operators_with_weights: List[Tuple[Operator, float]]) -> Optional[Operator]:
        """Выбрать оператора по весам с помощью weighted random choice"""
        if not operators_with_weights:
            return None
        
        operators = [op for op, _ in operators_with_weights]
        weights = [weight for _, weight in operators_with_weights]
        
        selected = random.choices(operators, weights=weights, k=1)
        return selected[0] if selected else None
    
    async def distribute_contact(self, source_id: int) -> Optional[Operator]:
        """Основная логика распределения обращения"""
        available_operators = await self.get_available_operators(source_id)
        
        if not available_operators:
            return None
        
        selected_operator = await self.select_operator_by_weight(available_operators)
        
        if selected_operator:
            current_load = await get_operator_current_load(self.db, selected_operator.id)
            if current_load >= selected_operator.load_limit:
                filtered_operators = [
                    (op, weight) for op, weight in available_operators 
                    if op.id != selected_operator.id
                ]
                return await self.select_operator_by_weight(filtered_operators)
        
        return selected_operator