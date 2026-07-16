import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import json
import logging

import models
import schemas
import crud
from database import engine, get_db
from agent.graph import graph
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI-First CRM API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow Vite frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/hcps", response_model=schemas.HCP)
def create_hcp(hcp: schemas.HCPCreate, db: Session = Depends(get_db)):
    return crud.create_hcp(db, hcp)

@app.get("/hcps", response_model=List[schemas.HCP])
def get_hcps(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_hcps(db, skip, limit)

@app.post("/interactions", response_model=schemas.Interaction)
def create_interaction(interaction: schemas.InteractionCreate, db: Session = Depends(get_db)):
    return crud.create_interaction(db, interaction)

@app.get("/interactions", response_model=List[schemas.Interaction])
def get_interactions(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_interactions(db, skip, limit)

@app.put("/interactions/{interaction_id}", response_model=schemas.Interaction)
def update_interaction(interaction_id: int, interaction: schemas.InteractionUpdate, db: Session = Depends(get_db)):
    db_interaction = crud.update_interaction(db, interaction_id, interaction)
    if not db_interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return db_interaction


# In-memory thread state for simplicity (in a real app, persist this)
threads = {}

@app.post("/chat")
def chat_endpoint(req: schemas.ChatRequest, db: Session = Depends(get_db)):
    # Initialize thread if not exists
    thread_id = "default_user"
    if thread_id not in threads:
        threads[thread_id] = {
            "messages": [],
            "last_interaction_id": req.interaction_id
        }
    
    if req.interaction_id:
        threads[thread_id]["last_interaction_id"] = req.interaction_id
        
    state = threads[thread_id]
    
    # Add new user message
    state["messages"].append(HumanMessage(content=req.message))
    
    # Run graph
    try:
        new_state = graph.invoke(state)
        # Update thread state
        threads[thread_id] = new_state
        
        # Extract the final AI message and any relevant tool data to sync with frontend
        ai_response = ""
        tool_data = None
        
        for msg in reversed(new_state["messages"]):
            if isinstance(msg, AIMessage) and msg.content:
                ai_response = msg.content
                break
                
        # Find the last log or edit interaction tool output to sync to frontend
        for msg in reversed(new_state["messages"]):
            if isinstance(msg, ToolMessage):
                if msg.name in ["log_interaction", "edit_interaction"]:
                    try:
                        tool_data = json.loads(msg.content)
                    except Exception:
                        pass
                    break
        
        # If the interaction was newly created, fetch the full record to send to frontend
        sync_interaction = None
        if tool_data and tool_data.get("interaction_id"):
            db_inter = crud.get_interaction(db, tool_data["interaction_id"])
            if db_inter:
                # Need to serialize using our pydantic schema
                sync_interaction = schemas.Interaction.model_validate(db_inter).model_dump()
                
        message_type = "warning" if "⚠️" in ai_response else "success"
                
        return {
            "reply": ai_response,
            "sync_data": sync_interaction,
            "message_type": message_type
        }
    except Exception as e:
        logging.error(f"Error in chat endpoint: {e}")
        return {"reply": "Sorry, I encountered an error processing your request.", "error": str(e)}

@app.get("/seed")
def seed_db(db: Session = Depends(get_db)):
    # Seed 3-5 sample HCPs
    hcps = [
        schemas.HCPCreate(name="Dr. Smith", specialty="Cardiology", institution="City Hospital"),
        schemas.HCPCreate(name="Dr. Patel", specialty="Neurology", institution="General Clinic"),
        schemas.HCPCreate(name="Dr. Jones", specialty="General Practice", institution="Westside Medical"),
        schemas.HCPCreate(name="Pharm. Lee", specialty="Pharmacy", institution="Community Rx")
    ]
    created = []
    for h in hcps:
        existing = crud.get_hcp_by_name(db, h.name)
        if not existing:
            created.append(crud.create_hcp(db, h))
    return {"message": f"Seeded {len(created)} HCPs."}

@app.get("/audit-log", response_model=List[schemas.AgentAuditLog])
def get_audit_logs(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_audit_logs(db, skip, limit)
