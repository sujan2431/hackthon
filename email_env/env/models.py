from pydantic import BaseModel, Field
from typing import List, Optional, Literal
from enum import Enum

class EmailStatus(str, Enum):
    UNREAD = "unread"
    READ = "read"
    REPLIED = "replied"
    ARCHIVED = "archived"
    DELETED = "deleted"

class EmailCategory(str, Enum):
    SPAM = "spam"
    IMPORTANT = "important"
    NORMAL = "normal"

class Email(BaseModel):
    id: str = Field(..., description="Unique email identifier")
    sender: str = Field(..., description="Email sender address")
    subject: str = Field(..., description="Email subject")
    body: str = Field(..., description="Email content")
    category: EmailCategory = Field(default=EmailCategory.NORMAL)
    status: EmailStatus = Field(default=EmailStatus.UNREAD)
    received_at: str = Field(..., description="Timestamp of reception")

class Observation(BaseModel):
    current_email: Optional[Email] = Field(None, description="Currently viewed email")
    inbox: List[Email] = Field(default_factory=list, description="List of emails in current inbox")
    action_history: List[str] = Field(default_factory=list, description="Log of previous actions")
    last_reward: float = Field(0.0)

class ActionType(str, Enum):
    REPLY = "reply"
    ARCHIVE = "archive"
    FORWARD = "forward"
    DELETE = "delete"
    NEXT = "next"

class Action(BaseModel):
    type: ActionType = Field(..., description="The action to take")
    email_id: str = Field(..., description="Target email ID")
    payload: Optional[str] = Field(None, description="Content for reply/forward")

class Reward(BaseModel):
    value: float = Field(..., description="Numerical reward value")
    reason: str = Field(..., description="Rationale for the reward assignment")
