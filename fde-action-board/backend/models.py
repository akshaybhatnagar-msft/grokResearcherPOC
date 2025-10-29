"""Database models."""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from .database import Base


class StarLevel(str, enum.Enum):
    """Account star level."""
    GOLD = "gold"
    SILVER = "silver"
    BRONZE = "bronze"


class SourceType(str, enum.Enum):
    """Source type."""
    MEETING = "meeting"
    EMAIL = "email"
    CHAT = "chat"
    DOC = "doc"


class TaskStatus(str, enum.Enum):
    """Task status."""
    OPEN = "open"
    WAITING = "waiting"
    DONE = "done"


class Account(Base):
    """Account model."""
    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    star_level = Column(Enum(StarLevel), default=StarLevel.BRONZE)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    sources = relationship("Source", back_populates="account")
    tasks = relationship("Task", back_populates="account")


class Person(Base):
    """Person model."""
    __tablename__ = "people"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    is_key_stakeholder = Column(Integer, default=0)  # 0 or 1 (SQLite boolean)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    owned_tasks = relationship("Task", back_populates="owner", foreign_keys="Task.owner_id")
    assigned_tasks = relationship("Task", back_populates="assignee", foreign_keys="Task.assignee_id")
    comments = relationship("Comment", back_populates="author")


class Source(Base):
    """Source model."""
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    type = Column(Enum(SourceType), nullable=False)
    title = Column(String, nullable=False)
    source_ref = Column(String)  # URL or reference to original source
    date = Column(DateTime, default=datetime.utcnow)
    account_id = Column(Integer, ForeignKey("accounts.id"))
    content = Column(Text)  # Original content for reference
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    account = relationship("Account", back_populates="sources")
    tasks = relationship("Task", back_populates="source")


class Task(Base):
    """Task model."""
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    owner_id = Column(Integer, ForeignKey("people.id"))
    assignee_id = Column(Integer, ForeignKey("people.id"))
    account_id = Column(Integer, ForeignKey("accounts.id"))
    source_id = Column(Integer, ForeignKey("sources.id"))

    # Task metadata
    due_date = Column(DateTime, nullable=True)
    status = Column(Enum(TaskStatus), default=TaskStatus.OPEN)
    confidence = Column(Float, default=0.0)  # 0.0 to 1.0
    priority_hint = Column(String)

    # Impact scoring
    impact_score = Column(Float, default=0.0)
    amount_or_kpi = Column(String)
    next_step_suggested = Column(Text)

    # Workstream
    workstream = Column(String)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    owner = relationship("Person", back_populates="owned_tasks", foreign_keys=[owner_id])
    assignee = relationship("Person", back_populates="assigned_tasks", foreign_keys=[assignee_id])
    account = relationship("Account", back_populates="tasks")
    source = relationship("Source", back_populates="tasks")
    comments = relationship("Comment", back_populates="task")


class Comment(Base):
    """Comment model."""
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    author_id = Column(Integer, ForeignKey("people.id"), nullable=False)
    body = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    task = relationship("Task", back_populates="comments")
    author = relationship("Person", back_populates="comments")
