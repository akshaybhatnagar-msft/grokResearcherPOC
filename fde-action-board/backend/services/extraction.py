"""Task extraction service using LLM."""
import json
from typing import List, Dict, Any
from openai import OpenAI
from ..config import settings
from ..schemas import ExtractedTaskData


class TaskExtractor:
    """Extract tasks from content using LLM."""

    def __init__(self):
        """Initialize the task extractor."""
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    def extract_tasks(self, content: str, source_type: str, account_name: str = None) -> List[ExtractedTaskData]:
        """
        Extract tasks from content using LLM.

        Args:
            content: The content to extract tasks from
            source_type: Type of source (meeting, email, chat, doc)
            account_name: Optional account name for context

        Returns:
            List of extracted tasks
        """
        system_prompt = self._get_system_prompt()
        user_prompt = self._get_user_prompt(content, source_type, account_name)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)
            tasks = []

            for task_data in result.get("tasks", []):
                try:
                    task = ExtractedTaskData(
                        title=task_data.get("title", ""),
                        description=task_data.get("description"),
                        assignee=task_data.get("assignee"),
                        owner=task_data.get("owner"),
                        account=task_data.get("account") or account_name,
                        due_date=task_data.get("due_date"),
                        amount_or_kpi=task_data.get("amount_or_kpi"),
                        next_step_suggested=task_data.get("next_step_suggested"),
                        confidence=float(task_data.get("confidence", 0.5)),
                        workstream=task_data.get("workstream")
                    )
                    tasks.append(task)
                except Exception as e:
                    print(f"Error parsing task: {e}")
                    continue

            return tasks

        except Exception as e:
            print(f"Error extracting tasks: {e}")
            return []

    def _get_system_prompt(self) -> str:
        """Get the system prompt for task extraction."""
        return """You are an expert at extracting action items and tasks from business communications.

Your job is to analyze meeting transcripts, emails, chat messages, and documents to identify:
- Explicit action items and tasks
- Implicit tasks and follow-ups
- Commitments and deadlines
- Ownership and accountability

For each task, extract:
- title: A clear, concise title (required)
- description: Additional context about the task
- assignee: The person assigned to do the task
- owner: The person who owns/tracks the task (often a manager)
- account: The customer/account this relates to (e.g., Unilever, Truist, McKesson)
- due_date: When it's due (if mentioned)
- amount_or_kpi: Any financial figures or KPI targets mentioned
- next_step_suggested: Specific next actions
- confidence: Your confidence in the extraction (0.0 to 1.0)
- workstream: The workstream or project area (e.g., "Trade Claims", "Supply Chain")

Common account names to recognize:
- Unilever
- Truist
- McKesson
- Best Buy
- Target
- Amazon

Common task patterns:
- "ACTION: [person] to [task]"
- "[Person] will [action]"
- "Next steps: [tasks]"
- "Follow up on [topic]"
- "Need to [action]"
- "[Person] agreed to [action]"

Return your response as a JSON object with a "tasks" array containing the extracted tasks.

Example response format:
{
  "tasks": [
    {
      "title": "Send exec proposal to CIO when timing opens",
      "description": "Prepare and send executive proposal summarizing FDE capabilities",
      "assignee": "Monty O'Kelley",
      "owner": "Vik Singh",
      "account": "Truist",
      "due_date": null,
      "amount_or_kpi": null,
      "next_step_suggested": "Draft email now; schedule send for next window",
      "confidence": 0.9,
      "workstream": "Executive Engagement"
    }
  ]
}"""

    def _get_user_prompt(self, content: str, source_type: str, account_name: str = None) -> str:
        """Get the user prompt with content to extract from."""
        account_context = f"This content is related to the account: {account_name}\n\n" if account_name else ""

        return f"""Extract all action items and tasks from the following {source_type} content.

{account_context}Content:
{content}

Analyze the content carefully and extract all explicit and implicit tasks, action items, and follow-ups.
For each task, provide as much detail as possible from the context.

Return the results as a JSON object with a "tasks" array."""


# Example few-shot examples based on actual content patterns
EXAMPLE_EXTRACTIONS = {
    "truist_meeting": {
        "content": """
Meeting: Intro: Microsoft Forward Deployed Engineers (FDE) & Truist
Attendees: Vik Singh, Monty O'Kelley, Kate Whitman

Action Items:
1. Monty to gather intel on Palantir competitive positioning
2. Send exec proposal and summary to CIO when timing opens
3. Schedule deep dive on fraud detection use case
4. Vik to align internal team on account strategy
""",
        "extracted": [
            {
                "title": "Gather intel on Palantir competitive positioning",
                "assignee": "Monty O'Kelley",
                "owner": "Vik Singh",
                "account": "Truist",
                "confidence": 0.95,
                "workstream": "Competitive Intelligence"
            },
            {
                "title": "Send exec proposal to CIO when timing opens",
                "assignee": "Monty O'Kelley",
                "owner": "Vik Singh",
                "account": "Truist",
                "next_step_suggested": "Draft email now; schedule send for next window",
                "confidence": 0.9,
                "workstream": "Executive Engagement"
            }
        ]
    },
    "unilever_meeting": {
        "content": """
Meeting: Unilever/Microsoft FDE Use Case Deep Dive - Trade Claims
Discussion: North America trade claims automation targeting €90M reduction

Key Points:
- Focus on Target and Amazon as MVP retailers
- Need data access to claims system
- Track CWA (Claims With Amazon) and overdue debt metrics
- Workshop scheduled for process walkthrough

Actions:
- Sharoon to coordinate data access with IT team
- Navid to prepare KPI dashboard mockup
- Schedule follow-up in 2 weeks
""",
        "extracted": [
            {
                "title": "Coordinate data access with IT team",
                "description": "Work with Unilever IT to get access to trade claims data for Target and Amazon",
                "assignee": "Sharoon Srivastava",
                "account": "Unilever",
                "amount_or_kpi": "€90M reduction target",
                "confidence": 0.95,
                "workstream": "Trade Claims - Data Access"
            },
            {
                "title": "Prepare KPI dashboard mockup",
                "description": "Create dashboard mockup showing CWA and overdue debt metrics",
                "assignee": "Navid Azimi",
                "account": "Unilever",
                "amount_or_kpi": "CWA, overdue debt",
                "confidence": 0.9,
                "workstream": "Trade Claims - Analytics"
            }
        ]
    }
}
