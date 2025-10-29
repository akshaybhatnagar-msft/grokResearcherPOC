# FDE Action Board

**A cross-source action & follow-up command center** that automatically extracts tasks from meetings, emails, chats, and documents, organizes them by account, and prioritizes by impact with one-click follow-ups.

## Overview

FDE Action Board helps you:
- **Extract tasks** from meeting transcripts, emails, and documents using AI
- **Prioritize by impact** using a sophisticated scoring algorithm
- **Track by account** with account-centric views (Unilever, Truist, McKesson, etc.)
- **Generate follow-ups** with one-click email and Teams message drafts
- **Close loops faster** with weekly review dashboards

## Features

### Core Capabilities

1. **AI-Powered Task Extraction**
   - Extracts action items from unstructured content
   - Identifies owners, assignees, due dates, and KPIs
   - Auto-resolves accounts and workstreams
   - Confidence scoring for each extraction

2. **Impact-Based Prioritization**
   - Financial impact scoring (€90M targets, KPIs)
   - Executive attention weighting
   - Urgency based on due dates
   - Account star-level (gold/silver/bronze) weighting

3. **Account-Centric Views**
   - Tasks organized by account and workstream
   - At-risk task identification
   - Done/Waiting/Open status tracking
   - Weekly review mode

4. **One-Click Follow-Ups**
   - AI-generated email drafts with context
   - Teams message templates
   - Source references included
   - Next step suggestions

## Architecture

```
┌─────────────────┐
│   Frontend      │  React + Tailwind CSS
│   (Vite)        │
└────────┬────────┘
         │
┌────────▼────────┐
│   Backend       │  FastAPI + SQLAlchemy
│   (Python)      │
└────────┬────────┘
         │
┌────────▼────────┐
│   Database      │  SQLite (local) / PostgreSQL (production)
└─────────────────┘

┌─────────────────┐
│   OpenAI API    │  GPT-4 for extraction & follow-ups
└─────────────────┘
```

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API Key
- Docker (optional, for containerized deployment)
- Azure CLI (for Azure deployment)

### Local Development

1. **Clone the repository**
   ```bash
   cd fde-action-board
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

3. **Install backend dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install frontend dependencies**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

5. **Run the backend**
   ```bash
   # From the root directory
   python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
   ```

6. **Run the frontend** (in a new terminal)
   ```bash
   cd frontend
   npm run dev
   ```

7. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Using Docker Compose

```bash
# Build and run
docker-compose up --build

# Access at http://localhost:8000
```

## Azure Deployment

### Option 1: One-Click Script Deployment

The easiest way to deploy to Azure:

```bash
# Make the script executable
chmod +x azure/app-service-deploy.sh

# Set your preferences (optional)
export RESOURCE_GROUP="my-fde-board-rg"
export LOCATION="eastus"
export APP_NAME="my-fde-board"

# Run deployment
./azure/app-service-deploy.sh
```

This script will:
1. Create an Azure Resource Group
2. Create an Azure Container Registry
3. Build and push your Docker image
4. Create an App Service Plan
5. Deploy the Web App
6. Configure all settings

**Total time: ~10-15 minutes**

### Option 2: Bicep Template Deployment

For Infrastructure as Code approach:

```bash
cd azure/bicep

# Make the script executable
chmod +x deploy.sh

# Deploy
./deploy.sh
```

### Option 3: Manual Deployment via Azure Portal

1. **Create Azure Resources**
   - Resource Group
   - Container Registry
   - App Service Plan (Linux, B1 or higher)
   - Web App (Container)

2. **Build and Push Docker Image**
   ```bash
   # Login to Azure
   az login

   # Login to ACR
   az acr login --name <your-registry-name>

   # Build and push
   docker build -t fde-action-board:latest .
   docker tag fde-action-board:latest <your-registry>.azurecr.io/fde-action-board:latest
   docker push <your-registry>.azurecr.io/fde-action-board:latest
   ```

3. **Configure Web App**
   - Go to Configuration → Application Settings
   - Add:
     - `OPENAI_API_KEY`: Your OpenAI API key
     - `WEBSITES_PORT`: 8000
     - `DATABASE_URL`: sqlite:////home/data/fde_action_board.db

4. **Restart the Web App**

### Post-Deployment

After deployment, you can:

**View logs:**
```bash
az webapp log tail --name <app-name> --resource-group <rg-name>
```

**Update the app:**
```bash
# Build new image
docker build -t fde-action-board:latest .
docker tag fde-action-board:latest <registry>.azurecr.io/fde-action-board:latest
docker push <registry>.azurecr.io/fde-action-board:latest

# Restart app
az webapp restart --name <app-name> --resource-group <rg-name>
```

## Usage Guide

### 1. Ingest Content

Navigate to **Ingest Content** and paste meeting transcripts, emails, or documents:

```
Meeting: Unilever/Microsoft FDE Use Case Deep Dive
Attendees: Vik Singh, Sharoon Srivastava

Discussion: Trade claims automation targeting €90M reduction

Action Items:
1. Sharoon to coordinate data access with IT team
2. Navid to prepare KPI dashboard mockup
3. Schedule follow-up in 2 weeks
```

Click **Extract Tasks** - the AI will identify and create tasks automatically.

### 2. View Dashboard

The dashboard shows:
- **Overdue** tasks (red alert)
- **This Week** tasks
- **High Impact** tasks (score > 70)
- **Completed** tasks

Tasks are grouped by account with status breakdowns.

### 3. Manage Tasks

- **Change Status**: Click dropdown to mark Open → Waiting → Done
- **Generate Nudge**: Click "Nudge" for AI-drafted follow-up emails
- **View Details**: See source, KPIs, workstream, confidence

### 4. Account View

- View all tasks for a specific account
- Grouped by workstream
- See at-risk count and completion stats
- Filter by star level (Gold/Silver/Bronze)

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key (required) | - |
| `OPENAI_MODEL` | Model to use | `gpt-4-turbo-preview` |
| `DATABASE_URL` | Database connection string | `sqlite:///./fde_action_board.db` |
| `CORS_ORIGINS` | Allowed CORS origins | `http://localhost:3000,http://localhost:5173` |
| `FINANCIAL_IMPACT_WEIGHT` | Weight for financial scoring | `0.4` |
| `EXEC_ATTENTION_WEIGHT` | Weight for exec attention | `0.3` |
| `URGENCY_WEIGHT` | Weight for urgency | `0.2` |
| `PIPELINE_WEIGHT` | Weight for account star level | `0.1` |

### Prioritization Algorithm

Impact score is calculated as:

```
ImpactScore = (0.4 × FinancialScore) +
              (0.3 × ExecScore) +
              (0.2 × UrgencyScore) +
              (0.1 × PipelineScore)
```

Where:
- **FinancialScore**: Based on KPIs, amounts, targets (0-100)
- **ExecScore**: Key stakeholder involvement + gating tasks (0-100)
- **UrgencyScore**: Days until due date (0-100)
- **PipelineScore**: Account star level (Gold=100, Silver=70, Bronze=40)

## API Reference

### Endpoints

#### Task Management
- `GET /api/tasks` - List tasks with filters
- `POST /api/tasks` - Create task
- `GET /api/tasks/{id}` - Get task details
- `PATCH /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task

#### Ingest
- `POST /api/ingest` - Ingest content and extract tasks

#### Follow-ups
- `POST /api/tasks/{id}/nudge` - Generate follow-up messages

#### Dashboard
- `GET /api/dashboard/stats` - Get dashboard statistics
- `GET /api/dashboard/by-account` - Get tasks grouped by account

#### Accounts
- `GET /api/accounts` - List accounts
- `POST /api/accounts` - Create account
- `PATCH /api/accounts/{id}` - Update account

Full API documentation available at `/docs` (Swagger UI).

## Data Model

### Core Entities

```yaml
Account:
  - name: str
  - star_level: gold|silver|bronze

Person:
  - name: str
  - email: str
  - is_key_stakeholder: bool

Source:
  - type: meeting|email|chat|doc
  - title: str
  - content: str
  - account_id: int

Task:
  - title: str
  - description: str
  - owner_id: int
  - assignee_id: int
  - account_id: int
  - source_id: int
  - status: open|waiting|done
  - impact_score: float
  - due_date: datetime
  - workstream: str
  - amount_or_kpi: str
```

## Troubleshooting

### Common Issues

**1. "OpenAI API key not configured"**
- Ensure `OPENAI_API_KEY` is set in your `.env` file or Azure app settings

**2. Database locked errors**
- SQLite has limitations with concurrent writes
- For production, consider PostgreSQL:
  ```bash
  DATABASE_URL=postgresql://user:pass@host:5432/dbname
  ```

**3. CORS errors in browser**
- Check `CORS_ORIGINS` includes your frontend URL
- For Azure, add your app domain to CORS origins

**4. Azure deployment fails**
- Verify Azure CLI is installed: `az --version`
- Check you're logged in: `az account show`
- Ensure you have sufficient Azure permissions

**5. Slow task extraction**
- Using `gpt-4-turbo-preview` is recommended
- For faster (but less accurate) results, try `gpt-3.5-turbo`

## Cost Estimates

### OpenAI API Costs
- Average extraction: ~1,000-2,000 tokens per request
- GPT-4 Turbo: ~$0.01-0.02 per extraction
- Monthly estimate (50 extractions/day): ~$30-40

### Azure Costs (Monthly)
- **Basic Tier (B1)**
  - App Service: ~$13/month
  - Container Registry: ~$5/month
  - Total: ~$18/month

- **Standard Tier (S1)** (Recommended)
  - App Service: ~$70/month
  - Container Registry: ~$5/month
  - Total: ~$75/month

## Security Considerations

1. **API Keys**: Always use environment variables or Azure Key Vault
2. **HTTPS**: Enable HTTPS only in Azure App Service settings
3. **Database**: For sensitive data, use PostgreSQL with encryption
4. **Authentication**: Consider adding Azure AD authentication for production
5. **CORS**: Restrict to specific domains in production

## Roadmap

### Phase 2 (Future Enhancements)
- Microsoft Graph integration for auto-ingest from Outlook/Teams
- Meeting prep sheet generator
- Account scorecards with time-to-close metrics
- Mobile app
- Slack/Teams bot integration
- Multi-tenant support
- Advanced analytics dashboard

## Support

For issues or questions:
- Create an issue in the repository
- Check the `/docs` endpoint for API documentation
- Review logs: `az webapp log tail --name <app-name> --resource-group <rg>`

## License

[Your License Here]

## Credits

Built for Microsoft FDE team to streamline action item tracking and follow-ups across customer engagements.

---

**Happy Task Tracking! 🚀**
