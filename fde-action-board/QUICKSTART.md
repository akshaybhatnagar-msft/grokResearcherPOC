# FDE Action Board - Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API Key ([Get one here](https://platform.openai.com/api-keys))

## Local Development (5 minutes)

### 1. Set up environment

```bash
cd fde-action-board
cp .env.example .env
```

Edit `.env` and add your OpenAI API key:
```
OPENAI_API_KEY=sk-your-key-here
```

### 2. Run the application

```bash
chmod +x start.sh
./start.sh
```

That's it! The app will:
- Install all dependencies
- Start the backend (http://localhost:8000)
- Start the frontend (http://localhost:3000)

### 3. Try it out

1. Open http://localhost:3000
2. Click **Ingest Content**
3. Paste this example:

```
Meeting: Unilever Trade Claims Review
Attendees: Vik Singh, Sharoon Srivastava

Discussion: Targeting €90M reduction in trade claims

Action Items:
1. Sharoon to get data access by Friday
2. Build KPI dashboard showing CWA metrics
3. Schedule follow-up meeting in 2 weeks
```

4. Click **Extract Tasks**
5. View your dashboard!

## Azure Deployment (15 minutes)

### Option 1: One-Click Script

```bash
chmod +x azure/app-service-deploy.sh
./azure/app-service-deploy.sh
```

Follow the prompts to enter your OpenAI API key.

### Option 2: Bicep Template

```bash
cd azure/bicep
chmod +x deploy.sh
./deploy.sh
```

## Docker Deployment

```bash
docker-compose up --build
```

Access at http://localhost:8000

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check API docs at http://localhost:8000/docs
- Customize prioritization weights in `.env`
- Add your team members and accounts

## Troubleshooting

**Can't start the app?**
- Check Python version: `python3 --version` (should be 3.11+)
- Check Node version: `node --version` (should be 18+)
- Verify OpenAI API key is set in `.env`

**Task extraction fails?**
- Verify your OpenAI API key is valid
- Check you have credits in your OpenAI account
- Review logs in terminal

**Need help?**
- Check [README.md](README.md) troubleshooting section
- View backend logs in terminal
- Open browser console for frontend errors

---

**Happy tracking! 🎯**
