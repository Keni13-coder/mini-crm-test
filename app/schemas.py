from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime

# Operator schemas
class OperatorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    active: bool = True
    load_limit: int = Field(default=10, ge=1)

class OperatorCreate(OperatorBase):
    pass

class OperatorUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    active: Optional[bool] = None
    load_limit: Optional[int] = Field(None, ge=1)

class Operator(OperatorBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime

# Source schemas
class SourceBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    code: str = Field(..., min_length=1, max_length=50)

class SourceCreate(SourceBase):
    pass

class Source(SourceBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime

# Lead schemas
class LeadBase(BaseModel):
    external_id: str = Field(..., min_length=1, max_length=255)
    email: Optional[str] = Field(None, max_length=255)
    phone: Optional[str] = Field(None, max_length=50)
    name: Optional[str] = Field(None, max_length=100)

class LeadCreate(LeadBase):
    pass

class Lead(LeadBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    created_at: datetime

# Contact schemas
class ContactBase(BaseModel):
    message: Optional[str] = None

class ContactCreate(ContactBase):
    lead_external_id: str = Field(..., min_length=1)
    source_id: int = Field(..., ge=1)

class Contact(ContactBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int]
    is_active: bool
    created_at: datetime

class ContactWithDetails(Contact):
    lead: Lead
    source: Source
    operator: Optional[Operator]

# OperatorSource schemas
class OperatorSourceCreate(BaseModel):
    operator_id: int = Field(..., ge=1)
    weight: float = Field(default=1.0, ge=0.1)

class OperatorSourceAssign(BaseModel):
    operators: List[OperatorSourceCreate]

class OperatorSource(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    operator_id: int
    source_id: int
    weight: float
    created_at: datetime
    operator: Operator

# Statistics schemas
class OperatorStats(BaseModel):
    operator_id: int
    operator_name: str
    total_contacts: int
    active_contacts: int
    load_percentage: float

class SourceStats(BaseModel):
    source_id: int
    source_name: str
    total_contacts: int
    assigned_contacts: int
    unassigned_contacts: int