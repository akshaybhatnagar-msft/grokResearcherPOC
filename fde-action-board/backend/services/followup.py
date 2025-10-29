"""Follow-up and nudge generation service."""
from typing import Dict
from openai import OpenAI
from ..config import settings
from ..models import Task


class FollowUpGenerator:
    """Generate follow-up emails and Teams messages."""

    def __init__(self):
        """Initialize the follow-up generator."""
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    def generate_nudge(self, task: Task) -> Dict[str, str]:
        """
        Generate a follow-up nudge (email and Teams message) for a task.

        Args:
            task: The task to generate a nudge for

        Returns:
            Dictionary with email_subject, email_body, and teams_message
        """
        system_prompt = self._get_system_prompt()
        user_prompt = self._get_user_prompt(task)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7
            )

            content = response.choices[0].message.content

            # Parse the response (expecting sections for subject, email, and teams)
            return self._parse_nudge_response(content, task)

        except Exception as e:
            print(f"Error generating nudge: {e}")
            return self._generate_fallback_nudge(task)

    def _get_system_prompt(self) -> str:
        """Get the system prompt for nudge generation."""
        return """You are a professional business communication assistant specializing in crafting effective follow-up messages.

Your task is to generate follow-up communications for action items and tasks. Your messages should be:
- Professional and concise
- Action-oriented with clear next steps
- Contextual, referencing the original source
- Polite but direct
- Time-aware (mention deadlines appropriately)

Generate THREE outputs:
1. EMAIL SUBJECT: A clear, concise subject line
2. EMAIL BODY: A well-formatted email with context and call-to-action
3. TEAMS MESSAGE: A shorter, more casual Teams message

Format your response exactly like this:

SUBJECT:
[Email subject line]

EMAIL:
[Email body with greeting, context, ask, and closing]

TEAMS:
[Shorter Teams message]"""

    def _get_user_prompt(self, task: Task) -> str:
        """Get the user prompt with task details."""
        # Build context
        assignee_name = task.assignee.name if task.assignee else "the team"
        owner_name = task.owner.name if task.owner else "the owner"
        account_name = task.account.name if task.account else "this account"
        source_info = ""

        if task.source:
            source_info = f"\nOriginal source: {task.source.title} ({task.source.type})"
            if task.source.source_ref:
                source_info += f"\nReference: {task.source.source_ref}"

        due_info = ""
        if task.due_date:
            due_info = f"\nDue date: {task.due_date.strftime('%B %d, %Y')}"

        workstream_info = ""
        if task.workstream:
            workstream_info = f"\nWorkstream: {task.workstream}"

        kpi_info = ""
        if task.amount_or_kpi:
            kpi_info = f"\nRelated metrics/KPIs: {task.amount_or_kpi}"

        next_steps = ""
        if task.next_step_suggested:
            next_steps = f"\nSuggested next steps: {task.next_step_suggested}"

        return f"""Generate a follow-up nudge for this task:

Task: {task.title}
Description: {task.description or "No additional description"}
Assigned to: {assignee_name}
Owner: {owner_name}
Account: {account_name}{source_info}{due_info}{workstream_info}{kpi_info}{next_steps}

Generate a professional follow-up communication that:
1. References the original discussion/meeting
2. Clearly states the action needed
3. Proposes next steps or a timeline
4. Is appropriate for the context (account name, workstream, etc.)

Remember to format your response with SUBJECT:, EMAIL:, and TEAMS: sections."""

    def _parse_nudge_response(self, content: str, task: Task) -> Dict[str, str]:
        """Parse the LLM response into structured nudge components."""
        result = {
            "email_subject": "",
            "email_body": "",
            "teams_message": ""
        }

        # Split by sections
        sections = content.split("\n\n")
        current_section = None

        for section in sections:
            section = section.strip()

            if section.startswith("SUBJECT:"):
                current_section = "subject"
                result["email_subject"] = section.replace("SUBJECT:", "").strip()
            elif section.startswith("EMAIL:"):
                current_section = "email"
                result["email_body"] = section.replace("EMAIL:", "").strip()
            elif section.startswith("TEAMS:"):
                current_section = "teams"
                result["teams_message"] = section.replace("TEAMS:", "").strip()
            elif current_section == "email":
                result["email_body"] += "\n\n" + section
            elif current_section == "teams":
                result["teams_message"] += "\n\n" + section

        # Fallback if parsing failed
        if not result["email_subject"]:
            result["email_subject"] = f"Follow-up: {task.title}"
        if not result["email_body"]:
            result["email_body"] = content
        if not result["teams_message"]:
            result["teams_message"] = content

        return result

    def _generate_fallback_nudge(self, task: Task) -> Dict[str, str]:
        """Generate a basic fallback nudge if LLM fails."""
        assignee_name = task.assignee.name if task.assignee else "team"
        account_name = task.account.name if task.account else "the account"

        source_ref = ""
        if task.source:
            source_ref = f" from our {task.source.title}"

        email_body = f"""Hi {assignee_name},

I wanted to follow up on the action item{source_ref}: {task.title}

"""

        if task.description:
            email_body += f"{task.description}\n\n"

        if task.next_step_suggested:
            email_body += f"Next steps: {task.next_step_suggested}\n\n"

        if task.due_date:
            email_body += f"Due date: {task.due_date.strftime('%B %d, %Y')}\n\n"

        email_body += f"""Could you provide an update on the status?

Thanks,
[Your name]"""

        teams_message = f"Hi {assignee_name}, checking in on: {task.title}. Can you share a quick status update?"

        return {
            "email_subject": f"Follow-up: {task.title} - {account_name}",
            "email_body": email_body,
            "teams_message": teams_message
        }
