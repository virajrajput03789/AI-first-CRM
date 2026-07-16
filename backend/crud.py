from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from datetime import datetime
import models
import schemas

# --- HCP CRUD ---
def get_hcp(db: Session, hcp_id: int):
    return db.query(models.HCP).filter(models.HCP.id == hcp_id).first()

def get_hcp_by_name(db: Session, name: str):
    return db.query(models.HCP).filter(models.HCP.name.ilike(f"%{name}%")).first()

def get_hcps(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.HCP).offset(skip).limit(limit).all()

def create_hcp(db: Session, hcp: schemas.HCPCreate):
    db_hcp = models.HCP(**hcp.model_dump())
    db.add(db_hcp)
    db.commit()
    db.refresh(db_hcp)
    return db_hcp


# --- Interaction CRUD ---
def get_interaction(db: Session, interaction_id: int):
    return db.query(models.Interaction)\
        .options(
            joinedload(models.Interaction.materials),
            joinedload(models.Interaction.attendees),
            joinedload(models.Interaction.follow_up_actions)
        )\
        .filter(models.Interaction.id == interaction_id).first()

def get_interactions(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Interaction)\
        .options(
            joinedload(models.Interaction.materials),
            joinedload(models.Interaction.attendees),
            joinedload(models.Interaction.follow_up_actions)
        )\
        .order_by(models.Interaction.date_time.desc())\
        .offset(skip).limit(limit).all()

def get_interactions_by_hcp(db: Session, hcp_id: int, limit: int = 5):
    return db.query(models.Interaction)\
        .filter(models.Interaction.hcp_id == hcp_id)\
        .order_by(models.Interaction.date_time.desc())\
        .limit(limit).all()

def create_interaction(db: Session, interaction: schemas.InteractionCreate):
    interaction_data = interaction.model_dump(exclude={"materials", "attendees", "follow_up_actions"})
    db_interaction = models.Interaction(**interaction_data)
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)

    if interaction.materials:
        for m in interaction.materials:
            db_m = models.InteractionMaterial(**m.model_dump(), interaction_id=db_interaction.id)
            db.add(db_m)
    
    if interaction.attendees:
        for a in interaction.attendees:
            db_a = models.InteractionAttendee(**a.model_dump(), interaction_id=db_interaction.id)
            db.add(db_a)

    if interaction.follow_up_actions:
        for f in interaction.follow_up_actions:
            db_f = models.FollowUpAction(**f.model_dump(), interaction_id=db_interaction.id)
            db.add(db_f)
            
    db.commit()
    db.refresh(db_interaction)
    return get_interaction(db, db_interaction.id)

def update_interaction(db: Session, interaction_id: int, interaction_update: schemas.InteractionUpdate):
    db_interaction = get_interaction(db, interaction_id)
    if not db_interaction:
        return None
    
    update_data = interaction_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_interaction, key, value)
    
    db.commit()
    db.refresh(db_interaction)
    return db_interaction

# --- Audit Log CRUD ---
def create_audit_log(db: Session, interaction_id: int | None, tool_name: str, input_payload: str, output_payload: str):
    db_log = models.AgentAuditLog(
        interaction_id=interaction_id,
        tool_name=tool_name,
        input_payload=input_payload,
        output_payload=output_payload
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log

def get_audit_logs(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.AgentAuditLog).order_by(models.AgentAuditLog.timestamp.desc()).offset(skip).limit(limit).all()
