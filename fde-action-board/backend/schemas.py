"""Pydantic schemas for API."""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from .models import StarLevel, SourceType, TaskStatus


# Account schemas
class AccountBase(BaseModel):
    name: str
    star_level: StarLevel = StarLevel.BRONZE


class AccountCreate(AccountBase):
    pass


class AccountUpdate(BaseModel):
    name: Optional[str] = None
    star_level: Optional[StarLevel] = None


class Account(AccountBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Person schemas
class PersonBase(BaseModel):
    name: str
    email: EmailStr
    is_key_stakeholder: bool = False


class PersonCreate(PersonBase):
    pass


class PersonUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    is_key_stakeholder: Optional[bool] = None


class Person(PersonBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Source schemas
class SourceBase(BaseModel):
    type: SourceType
    title: str
    source_ref: Optional[str] = None
    date: Optional[datetime] = None
    account_id: Optional[int] = None
    content: Optional[str] = None


class SourceCreate(SourceBase):
    pass


class Source(SourceBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Task schemas
class TaskBase(BaseModel):
    title: str
    description: Optional[str] = None
    owner_id: Optional[int] = None
    assignee_id: Optional[int] = None
    account_id: Optional[int] = None
    source_id: Optional[int] = None
    due_date: Optional[datetime] = None
    status: TaskStatus = TaskStatus.OPEN
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    priority_hint: Optional[str] = None
    amount_or_kpi: Optional[str] = None
    next_step_suggested: Optional[str] = None
    workstream: Optional[str] = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    owner_id: Optional[int] = None
    assignee_id: Optional[int] = None
    account_id: Optional[int] = None
    due_date: Optional[datetime] = None
    status: Optional[TaskStatus] = None
    confidence: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    priority_hint: Optional[str] = None
    amount_or_kpi: Optional[str] = None
    next_step_suggested: Optional[str] = None
    workstream: Optional[str] = None


class Task(TaskBase):
    id: int
    impact_score: float
    created_at: datetime
    updated_at: datetime
    owner: Optional[Person] = None
    assignee: Optional[Person] = None
    account: Optional[Account] = None
    source: Optional[Source] = None

    class Config:
        from_attributes = True


# Comment schemas
class CommentBase(BaseModel):
    body: str


class CommentCreate(CommentBase):
    task_id: int
    author_id: int


class Comment(CommentBase):
    id: int
    task_id: int
    author_id: int
    created_at: datetime
    author: Optional[Person] = None

    class Config:
        from_attributes = True


# Ingest schemas
class IngestRequest(BaseModel):
    """Request to ingest content and extract tasks."""
    content: str
    source_type: SourceType
    source_title: str
    source_ref: Optional[str] = None
    account_name: Optional[str] = None


class ExtractedTaskData(BaseModel):
    """Extracted task data from LLM."""
    title: str
    description: Optional[str] = None
    assignee: Optional[str] = None
    owner: Optional[str] = None
    account: Optional[str] = None
    due_date: Optional[str] = None
    amount_or_kpi: Optional[str] = None
    next_step_suggested: Optional[str] = None
    confidence: float = 0.0
    workstream: Optional[str] = None


class IngestResponse(BaseModel):
    """Response from ingest operation."""
    source_id: int
    extracted_tasks: List[ExtractedTaskData]
    created_tasks: List[Task]


# Nudge/Follow-up schemas
class NudgeRequest(BaseModel):
    """Request to generate a follow-up nudge."""
    task_id: int


class NudgeResponse(BaseModel):
    """Generated follow-up nudge."""
    task_id: int
    email_subject: str
    email_body: str
    teams_message: str


# Dashboard schemas
class TasksByAccount(BaseModel):
    """Tasks grouped by account."""
    account: Account
    tasks: List[Task]
    open_count: int
    waiting_count: int
    done_count: int
    at_risk_count: int


class DashboardStats(BaseModel):
    """Dashboard statistics."""
    total_tasks: int
    open_tasks: int
    waiting_tasks: int
    done_tasks: int
    overdue_tasks: int
    this_week_tasks: int
    high_impact_tasks: int
