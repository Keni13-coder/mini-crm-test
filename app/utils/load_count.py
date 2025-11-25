from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models import Contact

async def get_operator_current_load(db: AsyncSession, operator_id: int) -> int:
    """Получить текущую нагрузку оператора (количество активных обращений)"""
    result = await db.execute(
        select(func.count(Contact.id))
        .where(Contact.operator_id == operator_id)
        .where(Contact.is_active == True)
    )
    return result.scalar() or 0

async def get_operators_load_stats(db: AsyncSession) -> dict:
    """Получить статистику нагрузки всех операторов"""
    result = await db.execute(
        select(
            Contact.operator_id,
            func.count(Contact.id).label('active_contacts')
        )
        .where(Contact.is_active == True)
        .where(Contact.operator_id.isnot(None))
        .group_by(Contact.operator_id)
    )
    
    stats = {}
    for row in result:
        stats[row.operator_id] = row.active_contacts
    
    return stats