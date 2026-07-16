from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from models import InteractionTypeEnum, SentimentEnum, SourceEnum, MaterialTypeEnum

# --- HCP Schemas ---
class HCPBase(BaseModel):
    name: str
    specialty: Optional[str] = None
    institution: Optional[str] = None
    contact_info: Optional[str] = None

class HCPCreate(HCPBase):
    pass

class HCP(HCPBase):
    id: int

    class Config:
        from_attributes = True


# --- Material Schemas ---
class InteractionMaterialBase(BaseModel):
    material_name: str
    type: MaterialTypeEnum
    quantity: Optional[int] = None
    batch_no: Optional[str] = None

class InteractionMaterialCreate(InteractionMaterialBase):
    pass

class InteractionMaterial(InteractionMaterialBase):
    id: int
    interaction_id: int

    class Config:
        from_attributes = True


# --- Attendee Schemas ---
class InteractionAttendeeBase(BaseModel):
    attendee_name: str

class InteractionAttendeeCreate(InteractionAttendeeBase):
    pass

class InteractionAttendee(InteractionAttendeeBase):
    id: int
    interaction_id: int

    class Config:
        from_attributes = True


# --- FollowUpAction Schemas ---
class FollowUpActionBase(BaseModel):
    action_text: str
    due_date: Optional[datetime] = None
    assignee: Optional[str] = None
    status: Optional[str] = "pending"

class FollowUpActionCreate(FollowUpActionBase):
    pass

class FollowUpAction(FollowUpActionBase):
    id: int
    interaction_id: int

    class Config:
        from_attributes = True


# --- Interaction Schemas ---
class InteractionBase(BaseModel):
    hcp_id: int
    rep_id: Optional[str] = None
    interaction_type: InteractionTypeEnum
    date_time: datetime
    topics_discussed: Optional[str] = None
    sentiment: Optional[SentimentEnum] = None
    outcomes: Optional[str] = None
    source: SourceEnum

class InteractionCreate(InteractionBase):
    materials: Optional[List[InteractionMaterialCreate]] = []
    attendees: Optional[List[InteractionAttendeeCreate]] = []
    follow_up_actions: Optional[List[FollowUpActionCreate]] = []

class InteractionUpdate(BaseModel):
    interaction_type: Optional[InteractionTypeEnum] = None
    date_time: Optional[datetime] = None
    topics_discussed: Optional[str] = None
    sentiment: Optional[SentimentEnum] = None
    outcomes: Optional[str] = None

class Interaction(InteractionBase):
    id: int
    created_at: datetime
    updated_at: datetime
    materials: List[InteractionMaterial] = []
    attendees: List[InteractionAttendee] = []
    follow_up_actions: List[FollowUpAction] = []

    class Config:
        from_attributes = True


# --- Chat Request Schema ---
class ChatRequest(BaseModel):
    message: str
    interaction_id: Optional[int] = None

# --- Audit Log Schema ---
class AgentAuditLog(BaseModel):
    id: int
    interaction_id: Optional[int] = None
    tool_name: str
    input_payload: Optional[str] = None
    output_payload: Optional[str] = None
    timestamp: datetime

    class Config:
        from_attributes = True
