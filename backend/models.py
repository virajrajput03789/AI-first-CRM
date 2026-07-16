import enum
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

class SentimentEnum(str, enum.Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"

class SourceEnum(str, enum.Enum):
    form = "form"
    chat = "chat"

class InteractionTypeEnum(str, enum.Enum):
    meeting = "Meeting"
    call = "Call"
    email = "Email"
    conference = "Conference"
    sample_drop = "Sample Drop"

class HCP(Base):
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    specialty = Column(String(255), nullable=True)
    institution = Column(String(255), nullable=True)
    contact_info = Column(String(255), nullable=True)

    interactions = relationship("Interaction", back_populates="hcp")

class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)
    rep_id = Column(String(50), nullable=True) # Assume simple string for demo
    interaction_type = Column(Enum(InteractionTypeEnum), nullable=False)
    date_time = Column(DateTime, default=datetime.utcnow, nullable=False)
    topics_discussed = Column(Text, nullable=True)
    sentiment = Column(Enum(SentimentEnum), nullable=True)
    outcomes = Column(Text, nullable=True)
    source = Column(Enum(SourceEnum), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    hcp = relationship("HCP", back_populates="interactions")
    materials = relationship("InteractionMaterial", back_populates="interaction", cascade="all, delete-orphan")
    attendees = relationship("InteractionAttendee", back_populates="interaction", cascade="all, delete-orphan")
    follow_up_actions = relationship("FollowUpAction", back_populates="interaction", cascade="all, delete-orphan")
    audit_logs = relationship("AgentAuditLog", back_populates="interaction", cascade="all, delete-orphan")

class MaterialTypeEnum(str, enum.Enum):
    brochure = "brochure"
    sample = "sample"

class InteractionMaterial(Base):
    __tablename__ = "interaction_materials"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    material_name = Column(String(255), nullable=False)
    type = Column(Enum(MaterialTypeEnum), nullable=False)
    quantity = Column(Integer, nullable=True)
    batch_no = Column(String(100), nullable=True)

    interaction = relationship("Interaction", back_populates="materials")

class InteractionAttendee(Base):
    __tablename__ = "interaction_attendees"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    attendee_name = Column(String(255), nullable=False)

    interaction = relationship("Interaction", back_populates="attendees")

class FollowUpAction(Base):
    __tablename__ = "follow_up_actions"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=False)
    action_text = Column(String(500), nullable=False)
    due_date = Column(DateTime, nullable=True)
    assignee = Column(String(255), nullable=True)
    status = Column(String(50), default="pending")

    interaction = relationship("Interaction", back_populates="follow_up_actions")

class AgentAuditLog(Base):
    __tablename__ = "agent_audit_log"

    id = Column(Integer, primary_key=True, index=True)
    interaction_id = Column(Integer, ForeignKey("interactions.id"), nullable=True)
    tool_name = Column(String(100), nullable=False)
    input_payload = Column(Text, nullable=True) # Stored as JSON string
    output_payload = Column(Text, nullable=True) # Stored as JSON string
    timestamp = Column(DateTime, default=datetime.utcnow)

    interaction = relationship("Interaction", back_populates="audit_logs")
