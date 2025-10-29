"""Task prioritization and scoring service."""
from datetime import datetime, timedelta
from typing import Optional
from ..config import settings
from ..models import Task, TaskStatus, StarLevel


class TaskPrioritizer:
    """Calculate impact scores for tasks."""

    def __init__(self):
        """Initialize the prioritizer with weights from config."""
        self.financial_impact_weight = settings.financial_impact_weight
        self.exec_attention_weight = settings.exec_attention_weight
        self.urgency_weight = settings.urgency_weight
        self.pipeline_weight = settings.pipeline_weight

    def calculate_impact_score(
        self,
        amount_or_kpi: Optional[str] = None,
        is_key_stakeholder: bool = False,
        due_date: Optional[datetime] = None,
        star_level: Optional[StarLevel] = None,
        status: TaskStatus = TaskStatus.OPEN,
        is_gating: bool = False
    ) -> float:
        """
        Calculate impact score for a task.

        Formula:
        ImpactScore = (FinancialImpactWeight * financial_score)
                    + (ExecAttentionWeight * exec_score)
                    + (UrgencyWeight * urgency_score)
                    + (PipelineWeight * pipeline_score)

        Args:
            amount_or_kpi: Financial figures or KPI mentions
            is_key_stakeholder: Whether task involves key stakeholder
            due_date: Task due date
            star_level: Account star level
            status: Current task status
            is_gating: Whether this is a gating/blocking task

        Returns:
            Impact score (0.0 to 100.0)
        """
        # Financial impact score (0-100)
        financial_score = self._calculate_financial_score(amount_or_kpi)

        # Executive attention score (0-100)
        exec_score = self._calculate_exec_score(is_key_stakeholder, is_gating)

        # Urgency score (0-100)
        urgency_score = self._calculate_urgency_score(due_date, status)

        # Pipeline/account score (0-100)
        pipeline_score = self._calculate_pipeline_score(star_level)

        # Calculate weighted score
        impact_score = (
            self.financial_impact_weight * financial_score +
            self.exec_attention_weight * exec_score +
            self.urgency_weight * urgency_score +
            self.pipeline_weight * pipeline_score
        )

        return round(impact_score, 2)

    def _calculate_financial_score(self, amount_or_kpi: Optional[str]) -> float:
        """Calculate financial impact score."""
        if not amount_or_kpi:
            return 20.0  # Default low score

        amount_lower = amount_or_kpi.lower()

        # Look for high-value indicators
        if any(indicator in amount_lower for indicator in ["€90m", "$90m", "90m", "million"]):
            return 100.0
        elif any(indicator in amount_lower for indicator in ["kpi", "metric", "target", "goal"]):
            return 70.0
        elif any(indicator in amount_lower for indicator in ["€", "$", "revenue", "cost", "savings"]):
            return 60.0
        else:
            return 40.0

    def _calculate_exec_score(self, is_key_stakeholder: bool, is_gating: bool) -> float:
        """Calculate executive attention score."""
        score = 0.0

        if is_key_stakeholder:
            score += 60.0

        if is_gating:
            score += 40.0

        return min(score, 100.0) if score > 0 else 20.0

    def _calculate_urgency_score(self, due_date: Optional[datetime], status: TaskStatus) -> float:
        """Calculate urgency score based on due date and status."""
        if status == TaskStatus.DONE:
            return 0.0

        if not due_date:
            # No due date - check status
            if status == TaskStatus.WAITING:
                return 40.0
            return 50.0  # Open with no due date = medium urgency

        now = datetime.utcnow()
        days_until_due = (due_date - now).days

        if days_until_due < 0:
            # Overdue
            return 100.0
        elif days_until_due == 0:
            # Due today
            return 95.0
        elif days_until_due <= 2:
            # Due within 2 days
            return 85.0
        elif days_until_due <= 7:
            # Due this week
            return 70.0
        elif days_until_due <= 14:
            # Due within 2 weeks
            return 50.0
        else:
            # Due later
            return 30.0

    def _calculate_pipeline_score(self, star_level: Optional[StarLevel]) -> float:
        """Calculate pipeline/account importance score."""
        if not star_level:
            return 50.0

        star_scores = {
            StarLevel.GOLD: 100.0,
            StarLevel.SILVER: 70.0,
            StarLevel.BRONZE: 40.0
        }

        return star_scores.get(star_level, 50.0)

    def update_task_score(self, task: Task) -> Task:
        """
        Update the impact score for a task.

        Args:
            task: Task model instance

        Returns:
            Updated task
        """
        # Determine if from key stakeholder
        is_key_stakeholder = False
        if task.owner and hasattr(task.owner, 'is_key_stakeholder'):
            is_key_stakeholder = bool(task.owner.is_key_stakeholder)
        elif task.assignee and hasattr(task.assignee, 'is_key_stakeholder'):
            is_key_stakeholder = bool(task.assignee.is_key_stakeholder)

        # Determine star level
        star_level = None
        if task.account:
            star_level = task.account.star_level

        # Check if gating task
        is_gating = False
        if task.description or task.next_step_suggested:
            text = (task.description or "") + (task.next_step_suggested or "")
            is_gating = any(
                keyword in text.lower()
                for keyword in ["gating", "blocking", "prerequisite", "required", "dependency"]
            )

        # Calculate score
        task.impact_score = self.calculate_impact_score(
            amount_or_kpi=task.amount_or_kpi,
            is_key_stakeholder=is_key_stakeholder,
            due_date=task.due_date,
            star_level=star_level,
            status=task.status,
            is_gating=is_gating
        )

        return task
