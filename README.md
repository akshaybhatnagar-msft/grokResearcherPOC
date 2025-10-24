# Grok Research Agent

A deep research agent powered by xAI's Grok 4 Fast Reasoning model with iterative tool calling capabilities. The agent can conduct thorough research by breaking down complex queries, using available tools, and synthesizing findings into comprehensive answers.

## Features

- **Dual Provider Support**: Works with both xAI Direct API and Azure AI Foundry
- **Advanced Reasoning**: Utilizes Grok 4 Fast Reasoning model with visible reasoning traces
- **Tool Calling**: Iterative tool use for web search, database queries, and calculations
- **Real Web Search**: Integrated with SERP API for actual Google search results
- **Local Database**: Includes Northwind SQLite database for SQL query testing
- **Streaming Responses**: Real-time output of reasoning and responses
- **Session Tracking**: Detailed logging of iterations, tool usage, and reasoning tokens

## Prerequisites

- Python 3.8 or higher
- Virtual environment (venv)
- xAI API key (from https://x.ai/)
- SERP API key (from https://serpapi.com/)
- Azure credentials (optional, for Azure AI Foundry)

## Installation

1. Clone the repository:
```bash
cd grokResearcherPOC
```

2. Create and activate a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env and add your API keys
```

## Configuration

Create a `.env` file in the project root with the following variables:

```env
# xAI API Configuration
XAI_API_KEY=your_xai_api_key_here

# SERP API Configuration
SERPAPI_API_KEY=your_serpapi_key_here

# Azure AI Foundry Configuration (optional)
AZURE_OPENAI_ENDPOINT=https://your-endpoint.services.ai.azure.com/
MODEL_DEPLOYMENT_NAME=grok-4-fast-reasoning
```

### Getting API Keys

- **xAI API Key**: Sign up at https://x.ai/ and create an API key
- **SERP API Key**: Sign up at https://serpapi.com/ for web search functionality
- **Azure**: Configure via Azure CLI (`az login`) for MSAL authentication

## Usage

1. Activate your virtual environment:
```bash
source .venv/bin/activate
```

2. Run the research agent:
```bash
python src/main.py
```

3. Select your provider:
   - Option 1: xAI Direct API
   - Option 2: Azure AI Foundry (requires `az login`)

4. Enter your research question when prompted

## Available Tools

The research agent has access to the following tools:

### web_search
Search the web for information using SERP API (Google search).
- **Parameters**: `query` (string), `num_results` (integer, default: 5)
- **Example**: "Search for latest AI research papers"

### query_database
Execute SQL queries on the local Northwind database (SQLite).
- **Parameters**: `query` (SQL string)
- **Tables**: Categories, Products, Customers, Orders, OrderDetails
- **Example**: "SELECT * FROM Products WHERE UnitPrice > 50"

### calculate
Perform mathematical calculations safely.
- **Parameters**: `expression` (string)
- **Supported**: Basic arithmetic, abs, round, min, max, sum, len, pow
- **Example**: "Calculate (1234 + 5678) * 2"

## Example Queries

Try these research questions:

- "What are the latest developments in AI reasoning models? Search for recent news."
- "What products do we have in the database that cost more than $30? Show me the results."
- "Search for the current market cap of major tech companies and calculate the total."
- "Find information about quantum computing breakthroughs in 2025 and summarize the key findings."

## Project Structure

```
grokResearcherPOC/
├── src/
│   ├── grok_research_agent.py  # Core research agent class
│   ├── tools.py                # Tool implementations (search, database, calculate)
│   ├── main.py                 # Entry point with provider selection
│   └── setup_northwind_db.py   # Database initialization script
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (not in git)
├── .env.example               # Example environment file
├── northwind.db               # SQLite database (auto-created)
└── README.md                  # This file
```

## Advanced Configuration

### Max Iterations
Adjust the maximum number of research iterations in `src/main.py`:
```python
agent = GrokResearchAgent(
    provider=provider,
    model=model,
    max_iterations=100,  # Increase or decrease as needed
    verbose=True
)
```

### Model Selection
Change the model in `src/main.py`:
```python
model = "grok-4-fast-reasoning"  # or "grok-4-fast-non-reasoning"
```

## Troubleshooting

### Permission Denied on venv activation
Use `source .venv/bin/activate` instead of `.venv/bin/activate`

### SERP API Errors
Verify your SERPAPI_API_KEY is set correctly in `.env`

### Azure Authentication Errors
Run `az login` before selecting Azure as provider

### Database Not Found
The Northwind database is created automatically on first run. To recreate:
```bash
rm northwind.db
python src/setup_northwind_db.py
```

## License

See LICENSE file for details.
