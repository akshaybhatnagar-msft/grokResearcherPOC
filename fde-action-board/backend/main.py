"""Main FastAPI application."""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, timedelta

from .config import settings
from .database import get_db, init_db
from . import models, schemas
from .services.extraction import TaskExtractor
from .services.prioritization import TaskPrioritizer
from .services.followup import FollowUpGenerator

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Cross-source action & follow-up command center"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
task_extractor = TaskExtractor()
task_prioritizer = TaskPrioritizer()
followup_generator = FollowUpGenerator()


# Initialize database on startup
@app.on_event("startup")
def startup_event():
    """Initialize database on startup."""
    init_db()


# Health check
@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "version": settings.app_version}


# Account endpoints
@app.get("/api/accounts", response_model=List[schemas.Account])
def list_accounts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all accounts."""
    accounts = db.query(models.Account).offset(skip).limit(limit).all()
    return accounts


@app.post("/api/accounts", response_model=schemas.Account, status_code=status.HTTP_201_CREATED)
def create_account(
    account: schemas.AccountCreate,
    db: Session = Depends(get_db)
):
    """Create a new account."""
    # Check if account already exists
    existing = db.query(models.Account).filter(models.Account.name == account.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Account already exists")

    db_account = models.Account(**account.model_dump())
    db.add(db_account)
    db.commit()
    db.refresh(db_account)
    return db_account


@app.get("/api/accounts/{account_id}", response_model=schemas.Account)
def get_account(account_id: int, db: Session = Depends(get_db)):
    """Get a specific account."""
    account = db.query(models.Account).filter(models.Account.id == account_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    return account


@app.patch("/api/accounts/{account_id}", response_model=schemas.Account)
def update_account(
    account_id: int,
    account: schemas.AccountUpdate,
    db: Session = Depends(get_db)
):
    """Update an account."""
    db_account = db.query(models.Account).filter(models.Account.id == account_id).first()
    if not db_account:
        raise HTTPException(status_code=404, detail="Account not found")

    update_data = account.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_account, field, value)

    db_account.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_account)
    return db_account


# Person endpoints
@app.get("/api/people", response_model=List[schemas.Person])
def list_people(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all people."""
    people = db.query(models.Person).offset(skip).limit(limit).all()
    return people


@app.post("/api/people", response_model=schemas.Person, status_code=status.HTTP_201_CREATED)
def create_person(
    person: schemas.PersonCreate,
    db: Session = Depends(get_db)
):
    """Create a new person."""
    # Check if person already exists
    existing = db.query(models.Person).filter(models.Person.email == person.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Person already exists")

    db_person = models.Person(**person.model_dump())
    db.add(db_person)
    db.commit()
    db.refresh(db_person)
    return db_person


@app.get("/api/people/{person_id}", response_model=schemas.Person)
def get_person(person_id: int, db: Session = Depends(get_db)):
    """Get a specific person."""
    person = db.query(models.Person).filter(models.Person.id == person_id).first()
    if not person:
        raise HTTPException(status_code=404, detail="Person not found")
    return person


# Task endpoints
@app.get("/api/tasks", response_model=List[schemas.Task])
def list_tasks(
    account_id: Optional[int] = None,
    owner_id: Optional[int] = None,
    assignee_id: Optional[int] = None,
    status: Optional[models.TaskStatus] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List tasks with optional filters."""
    query = db.query(models.Task)

    if account_id:
        query = query.filter(models.Task.account_id == account_id)
    if owner_id:
        query = query.filter(models.Task.owner_id == owner_id)
    if assignee_id:
        query = query.filter(models.Task.assignee_id == assignee_id)
    if status:
        query = query.filter(models.Task.status == status)

    tasks = query.order_by(models.Task.impact_score.desc()).offset(skip).limit(limit).all()
    return tasks


@app.get("/api/tasks/{task_id}", response_model=schemas.Task)
def get_task(task_id: int, db: Session = Depends(get_db)):
    """Get a specific task."""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/api/tasks", response_model=schemas.Task, status_code=status.HTTP_201_CREATED)
def create_task(
    task: schemas.TaskCreate,
    db: Session = Depends(get_db)
):
    """Create a new task."""
    db_task = models.Task(**task.model_dump())

    # Calculate impact score
    task_prioritizer.update_task_score(db_task)

    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task


@app.patch("/api/tasks/{task_id}", response_model=schemas.Task)
def update_task(
    task_id: int,
    task: schemas.TaskUpdate,
    db: Session = Depends(get_db)
):
    """Update a task."""
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    update_data = task.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_task, field, value)

    # Recalculate impact score
    task_prioritizer.update_task_score(db_task)

    db_task.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(db_task)
    return db_task


@app.delete("/api/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    """Delete a task."""
    db_task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    db.delete(db_task)
    db.commit()
    return None


# Ingest endpoint
@app.post("/api/ingest", response_model=schemas.IngestResponse)
def ingest_content(
    ingest: schemas.IngestRequest,
    db: Session = Depends(get_db)
):
    """
    Ingest content and extract tasks.

    This endpoint takes content (meeting transcript, email, etc.) and:
    1. Creates a Source record
    2. Extracts tasks using LLM
    3. Creates Task records with impact scores
    4. Links tasks to accounts and people (creating them if needed)
    """
    # Create source record
    account = None
    if ingest.account_name:
        account = db.query(models.Account).filter(models.Account.name == ingest.account_name).first()
        if not account:
            account = models.Account(name=ingest.account_name)
            db.add(account)
            db.commit()
            db.refresh(account)

    source = models.Source(
        type=ingest.source_type,
        title=ingest.source_title,
        source_ref=ingest.source_ref,
        account_id=account.id if account else None,
        content=ingest.content
    )
    db.add(source)
    db.commit()
    db.refresh(source)

    # Extract tasks
    extracted_tasks = task_extractor.extract_tasks(
        content=ingest.content,
        source_type=ingest.source_type.value,
        account_name=ingest.account_name
    )

    # Create task records
    created_tasks = []
    for extracted in extracted_tasks:
        # Find or create account
        task_account = None
        if extracted.account:
            task_account = db.query(models.Account).filter(models.Account.name == extracted.account).first()
            if not task_account:
                task_account = models.Account(name=extracted.account)
                db.add(task_account)
                db.commit()
                db.refresh(task_account)

        # Find or create assignee
        assignee = None
        if extracted.assignee:
            assignee = db.query(models.Person).filter(models.Person.name == extracted.assignee).first()
            if not assignee:
                # Create with a placeholder email
                assignee = models.Person(
                    name=extracted.assignee,
                    email=f"{extracted.assignee.lower().replace(' ', '.')}@placeholder.com"
                )
                db.add(assignee)
                db.commit()
                db.refresh(assignee)

        # Find or create owner
        owner = None
        if extracted.owner:
            owner = db.query(models.Person).filter(models.Person.name == extracted.owner).first()
            if not owner:
                owner = models.Person(
                    name=extracted.owner,
                    email=f"{extracted.owner.lower().replace(' ', '.')}@placeholder.com"
                )
                db.add(owner)
                db.commit()
                db.refresh(owner)

        # Parse due date
        due_date = None
        if extracted.due_date:
            try:
                due_date = datetime.fromisoformat(extracted.due_date)
            except:
                pass

        # Create task
        task = models.Task(
            title=extracted.title,
            description=extracted.description,
            owner_id=owner.id if owner else None,
            assignee_id=assignee.id if assignee else None,
            account_id=task_account.id if task_account else None,
            source_id=source.id,
            due_date=due_date,
            confidence=extracted.confidence,
            amount_or_kpi=extracted.amount_or_kpi,
            next_step_suggested=extracted.next_step_suggested,
            workstream=extracted.workstream
        )

        # Calculate impact score
        task_prioritizer.update_task_score(task)

        db.add(task)
        db.commit()
        db.refresh(task)
        created_tasks.append(task)

    return schemas.IngestResponse(
        source_id=source.id,
        extracted_tasks=extracted_tasks,
        created_tasks=created_tasks
    )


# Nudge/Follow-up endpoint
@app.post("/api/tasks/{task_id}/nudge", response_model=schemas.NudgeResponse)
def generate_nudge(task_id: int, db: Session = Depends(get_db)):
    """Generate a follow-up nudge for a task."""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    nudge = followup_generator.generate_nudge(task)

    return schemas.NudgeResponse(
        task_id=task_id,
        email_subject=nudge["email_subject"],
        email_body=nudge["email_body"],
        teams_message=nudge["teams_message"]
    )


# Dashboard endpoints
@app.get("/api/dashboard/stats", response_model=schemas.DashboardStats)
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics."""
    total_tasks = db.query(models.Task).count()
    open_tasks = db.query(models.Task).filter(models.Task.status == models.TaskStatus.OPEN).count()
    waiting_tasks = db.query(models.Task).filter(models.Task.status == models.TaskStatus.WAITING).count()
    done_tasks = db.query(models.Task).filter(models.Task.status == models.TaskStatus.DONE).count()

    # Overdue tasks
    now = datetime.utcnow()
    overdue_tasks = db.query(models.Task).filter(
        models.Task.due_date < now,
        models.Task.status != models.TaskStatus.DONE
    ).count()

    # This week tasks
    week_end = now + timedelta(days=7)
    this_week_tasks = db.query(models.Task).filter(
        models.Task.due_date >= now,
        models.Task.due_date <= week_end,
        models.Task.status != models.TaskStatus.DONE
    ).count()

    # High impact tasks (score > 70)
    high_impact_tasks = db.query(models.Task).filter(
        models.Task.impact_score > 70,
        models.Task.status != models.TaskStatus.DONE
    ).count()

    return schemas.DashboardStats(
        total_tasks=total_tasks,
        open_tasks=open_tasks,
        waiting_tasks=waiting_tasks,
        done_tasks=done_tasks,
        overdue_tasks=overdue_tasks,
        this_week_tasks=this_week_tasks,
        high_impact_tasks=high_impact_tasks
    )


@app.get("/api/dashboard/by-account", response_model=List[schemas.TasksByAccount])
def get_tasks_by_account(db: Session = Depends(get_db)):
    """Get tasks grouped by account."""
    accounts = db.query(models.Account).all()
    result = []

    for account in accounts:
        tasks = db.query(models.Task).filter(models.Task.account_id == account.id).all()

        open_count = sum(1 for t in tasks if t.status == models.TaskStatus.OPEN)
        waiting_count = sum(1 for t in tasks if t.status == models.TaskStatus.WAITING)
        done_count = sum(1 for t in tasks if t.status == models.TaskStatus.DONE)

        # At-risk count (overdue or high impact + open)
        now = datetime.utcnow()
        at_risk_count = sum(
            1 for t in tasks
            if t.status != models.TaskStatus.DONE and (
                (t.due_date and t.due_date < now) or
                (t.impact_score > 70)
            )
        )

        result.append(schemas.TasksByAccount(
            account=account,
            tasks=tasks,
            open_count=open_count,
            waiting_count=waiting_count,
            done_count=done_count,
            at_risk_count=at_risk_count
        ))

    return result


# Comment endpoints
@app.get("/api/tasks/{task_id}/comments", response_model=List[schemas.Comment])
def list_task_comments(task_id: int, db: Session = Depends(get_db)):
    """List comments for a task."""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    comments = db.query(models.Comment).filter(models.Comment.task_id == task_id).all()
    return comments


@app.post("/api/tasks/{task_id}/comments", response_model=schemas.Comment, status_code=status.HTTP_201_CREATED)
def create_comment(
    task_id: int,
    comment: schemas.CommentCreate,
    db: Session = Depends(get_db)
):
    """Create a comment on a task."""
    task = db.query(models.Task).filter(models.Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    db_comment = models.Comment(**comment.model_dump())
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)
