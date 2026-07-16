from typing import Optional, List
from pydantic import BaseModel, Field

class LogInteractionResult(BaseModel):
    hcp_name: str = Field(description="Name of the HCP")
    interaction_type: str = Field(description="Type of interaction (Meeting, Call, Email, Conference, Sample Drop)")
    topics_discussed: str = Field(description="Summary of topics discussed (1-2 lines)")
    materials_shared: List[str] = Field(description="List of materials or brochures shared")
    samples_dropped: List[dict] = Field(description="List of samples dropped, each with 'name' and 'quantity'")
    sentiment: str = Field(description="Sentiment of the HCP (positive, neutral, negative)")
    outcomes: str = Field(description="Key outcomes or agreements")
    follow_up_actions: List[dict] = Field(description="List of follow-ups, each with 'action' and 'due_date' (ISO string)")
    attendees: List[str] = Field(description="List of other attendees")

class EditInteractionResult(BaseModel):
    interaction_type: Optional[str] = Field(default=None, description="Updated type of interaction")
    topics_discussed: Optional[str] = Field(default=None, description="Updated topics discussed")
    sentiment: Optional[str] = Field(default=None, description="Updated sentiment (positive, neutral, negative)")
    outcomes: Optional[str] = Field(default=None, description="Updated outcomes")
