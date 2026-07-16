from langchain_core.tools import tool
from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from datetime import datetime
import json

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import schemas
import models
import crud
from database import SessionLocal

RISKY_KEYWORDS = [
    "off-label", "off label", "adverse event", "unapproved use", 
    "black box warning", "side effects worsened", "safety concern", 
    "reportable event"
]

from pydantic import BaseModel, Field, field_validator
from typing import List, Optional, Literal, Any

def coerce_to_string_list(v: Any) -> list:
    if v is None:
        return []
    if isinstance(v, str):
        return [item.strip() for item in v.split(",") if item.strip()]
    if isinstance(v, list):
        return v
    return [v]

def coerce_to_dict_list(v: Any) -> list:
    if v is None:
        return []
    if isinstance(v, dict):
        return [v]
    if isinstance(v, str):
        try:
            parsed = json.loads(v)
            if isinstance(parsed, dict):
                return [parsed]
            if isinstance(parsed, list):
                return parsed
        except Exception:
            pass
        return []
    if isinstance(v, list):
        return v
    return []

class LogInteractionInput(BaseModel):
    hcp_name: str
    interaction_type: str
    topics_discussed: str
    sentiment: Literal["positive", "neutral", "negative"]
    materials_shared: List[str] = Field(default_factory=list, description='materials_shared must always be a JSON array of strings, e.g. ["brochures"], even if there is only one item — never a plain string.')
    samples_dropped: List[dict] = Field(default_factory=list)
    attendees: List[str] = Field(default_factory=list)
    outcomes: str = ""
    follow_up_actions: List[dict] = Field(default_factory=list, description="List of follow-up actions. For 'due_date', provide the raw relative date phrase (e.g., 'next Tuesday'). Do NOT compute the date yourself.")

    @field_validator('materials_shared', 'attendees', mode='before')
    @classmethod
    def validate_string_lists(cls, v):
        return coerce_to_string_list(v)

    @field_validator('samples_dropped', 'follow_up_actions', mode='before')
    @classmethod
    def validate_dict_lists(cls, v):
        return coerce_to_dict_list(v)

@tool(args_schema=LogInteractionInput)
def log_interaction(
    hcp_name: str,
    interaction_type: str,
    topics_discussed: str,
    sentiment: Literal["positive", "neutral", "negative"],
    materials_shared: List[str] = None,
    samples_dropped: List[dict] = None,
    attendees: List[str] = None,
    outcomes: str = "",
    follow_up_actions: List[dict] = None
):
    """
    Log a new interaction with an HCP. Use this when the user describes a visit, meeting, or interaction with a doctor.
    """
    materials_shared = materials_shared or []
    samples_dropped = samples_dropped or []
    attendees = attendees or []
    follow_up_actions = follow_up_actions or []

    db = SessionLocal()
    try:
        # Entity resolution: fuzzy match HCP
        hcp = crud.get_hcp_by_name(db, hcp_name)
        if not hcp:
            hcp_create = schemas.HCPCreate(name=hcp_name, specialty="Unknown")
            hcp = crud.create_hcp(db, hcp_create)

        materials_create = []
        for m in materials_shared:
            materials_create.append(schemas.InteractionMaterialCreate(material_name=m, type=models.MaterialTypeEnum.brochure))
        for s in samples_dropped:
            name = s.get("name", "Unknown Sample")
            qty = s.get("quantity", 1)
            materials_create.append(schemas.InteractionMaterialCreate(material_name=name, type=models.MaterialTypeEnum.sample, quantity=qty))
            
        attendees_create = [schemas.InteractionAttendeeCreate(attendee_name=a) for a in attendees]
        
        follow_ups_create = []
        for f in follow_up_actions:
            action = f.get("action", "")
            due = f.get("due_date", None)
            dt = parse_relative_date(due) if due else None
            follow_ups_create.append(schemas.FollowUpActionCreate(action_text=action, due_date=dt))

        type_enum = models.InteractionTypeEnum.meeting
        for val in models.InteractionTypeEnum:
            if val.value.lower() == interaction_type.lower():
                type_enum = val
                break

        interaction_create = schemas.InteractionCreate(
            hcp_id=hcp.id,
            interaction_type=type_enum,
            date_time=datetime.utcnow(),
            topics_discussed=topics_discussed,
            sentiment=models.SentimentEnum(sentiment) if sentiment else None,
            outcomes=outcomes,
            source=models.SourceEnum.chat,
            materials=materials_create,
            attendees=attendees_create,
            follow_up_actions=follow_ups_create
        )

        interaction = crud.create_interaction(db, interaction_create)
        
        # Log to audit log
        input_payload_dict = {
            "hcp_name": hcp_name,
            "interaction_type": interaction_type,
            "topics_discussed": topics_discussed,
            "sentiment": sentiment,
            "materials_shared": materials_shared,
            "samples_dropped": samples_dropped,
            "attendees": attendees,
            "outcomes": outcomes,
            "follow_up_actions": follow_up_actions
        }
        input_payload = json.dumps(input_payload_dict)
        crud.create_audit_log(db, interaction.id, "log_interaction", input_payload, json.dumps({"interaction_id": interaction.id}))

        db.refresh(interaction)
        return {
            "success": True,
            "interaction_id": interaction.id,
            "hcp_name": hcp.name,
            "interaction_type": interaction.interaction_type.value,
            "topics": interaction.topics_discussed,
            "sentiment": interaction.sentiment.value if interaction.sentiment else None
        }
    finally:
        db.close()

@tool
def edit_interaction(
    interaction_id: int,
    interaction_type: Optional[str] = None,
    sentiment: Optional[Literal["positive", "neutral", "negative"]] = None,
    outcomes: Optional[str] = None
):
    """
    Edit an existing interaction. Use this when the user asks to change or update a detail of the interaction they just logged or a specific interaction.
    """
    db = SessionLocal()
    try:
        interaction = crud.get_interaction(db, interaction_id)
        if not interaction:
            return {"error": f"Interaction {interaction_id} not found."}
            
        update_data = {}
        if interaction_type:
            for val in models.InteractionTypeEnum:
                if val.value.lower() == interaction_type.lower():
                    update_data["interaction_type"] = val
                    break
        if sentiment:
            update_data["sentiment"] = models.SentimentEnum(sentiment)
        if outcomes:
            update_data["outcomes"] = outcomes

        if update_data:
            interaction_update = schemas.InteractionUpdate(**update_data)
            crud.update_interaction(db, interaction_id, interaction_update)
            
            input_payload = json.dumps({
                "interaction_id": interaction_id,
                "interaction_type": interaction_type,
                "sentiment": sentiment,
                "outcomes": outcomes
            })
            crud.create_audit_log(db, interaction_id, "edit_interaction", input_payload, '{"status": "success"}')
            
        return {"success": True, "interaction_id": interaction_id, "updated_fields": list(update_data.keys())}
    finally:
        db.close()

import re
from datetime import timedelta

def parse_relative_date(date_phrase: str, reference_date: datetime = None) -> datetime:
    """
    Parses a relative date phrase like 'next Tuesday', 'tomorrow', 'in 3 days' into a datetime object.
    Defaults to returning reference_date (or today) if parsing fails.
    """
    if not date_phrase:
        return None
    
    ref = reference_date or datetime.utcnow()
    phrase = date_phrase.lower().strip()
    
    try:
        return datetime.fromisoformat(phrase.replace('Z', '+00:00'))
    except ValueError:
        pass
        
    if "today" in phrase:
        return ref
    elif "tomorrow" in phrase:
        return ref + timedelta(days=1)
        
    in_days_match = re.search(r"in\s+(\d+)\s+days?", phrase)
    if in_days_match:
        days = int(in_days_match.group(1))
        return ref + timedelta(days=days)
        
    days_of_week = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
    for i, day in enumerate(days_of_week):
        if day in phrase:
            current_weekday = ref.weekday()
            days_ahead = i - current_weekday
            if days_ahead <= 0 or "next" in phrase:
                if days_ahead <= 0 and "next" not in phrase:
                    days_ahead += 7
                elif "next" in phrase:
                    if days_ahead <= 0:
                        days_ahead += 7
            return ref + timedelta(days=days_ahead)
            
    if "next week" in phrase:
        return ref + timedelta(days=7)
        
    return ref

@tool
def schedule_followup(
    interaction_id: int,
    action_text: str,
    due_date: str,
    assignee: str = "Self"
):
    """
    Schedule a follow-up action for a specific interaction.
    due_date should be the raw relative date phrase (e.g., 'next Tuesday', 'tomorrow', 'in 3 days'). Do NOT compute the date yourself.
    """
    db = SessionLocal()
    try:
        dt = parse_relative_date(due_date) if due_date else datetime.utcnow()
        f = models.FollowUpAction(
            interaction_id=interaction_id,
            action_text=action_text,
            due_date=dt,
            assignee=assignee
        )
        db.add(f)
        db.commit()
        db.refresh(f)
        
        input_payload = json.dumps({
            "interaction_id": interaction_id,
            "action_text": action_text,
            "due_date": due_date,
            "assignee": assignee
        })
        crud.create_audit_log(db, interaction_id, "schedule_followup", input_payload, '{"status": "success"}')
        return {"success": True, "followup_id": f.id}
    finally:
        db.close()

@tool
def fetch_hcp_history(hcp_name: str):
    """
    Fetch the past interaction history for a given HCP. Use this to provide context to the rep about previous visits.
    """
    db = SessionLocal()
    try:
        hcp = crud.get_hcp_by_name(db, hcp_name)
        if not hcp:
            return {"message": f"No history found for {hcp_name}."}
            
        interactions = crud.get_interactions_by_hcp(db, hcp.id, limit=3)
        history = []
        for ix in interactions:
            history.append({
                "date": ix.date_time.isoformat(),
                "type": ix.interaction_type.value,
                "sentiment": ix.sentiment.value if ix.sentiment else "unknown",
                "topics": ix.topics_discussed
            })
            
        input_payload = json.dumps({"hcp_name": hcp_name})
        crud.create_audit_log(db, None, "fetch_hcp_history", input_payload, json.dumps({"count": len(history)}))
        return {"hcp": hcp.name, "recent_interactions": history}
    finally:
        db.close()

@tool
def sentiment_compliance_check(interaction_id: int, user_message: str):
    """
    Run a compliance check on an interaction. It checks if the sentiment was negative or if risky keywords appear.
    You must pass the raw, original user message text in `user_message`.
    """
    db = SessionLocal()
    try:
        interaction = crud.get_interaction(db, interaction_id)
        if not interaction:
            return {"error": "Interaction not found."}
            
        flagged = False
        reasons = []
        
        if interaction.sentiment == models.SentimentEnum.negative:
            flagged = True
            reasons.append("Negative sentiment recorded.")
            
        import re
        msg_lower = user_message.lower()
        matched_keywords = []
        for kw in RISKY_KEYWORDS:
            # Escape the keyword to handle any regex special chars, though none exist currently
            # \b ensures we match whole words/phrases, not partial substrings
            pattern = r'\b' + re.escape(kw.lower()) + r'\b'
            if re.search(pattern, msg_lower):
                matched_keywords.append(kw)
        
        if matched_keywords:
            flagged = True
            reasons.append(f"Potentially risky keywords detected: {', '.join(matched_keywords)}.")
            
        reason_str = " ".join(reasons)
        
        input_payload = json.dumps({"interaction_id": interaction_id, "user_message": user_message})
        crud.create_audit_log(db, interaction_id, "sentiment_compliance_check", input_payload, json.dumps({"flagged": flagged, "reason": reason_str}))
        
        return {"flagged": flagged, "reason": reason_str.strip()}
    finally:
        db.close()
