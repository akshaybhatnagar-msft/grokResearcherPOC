from grok_research_agent import GrokResearchAgent
from tools import web_search, calculate, read_document, query_database
from setup_northwind_db import setup_northwind_database
from dotenv import load_dotenv
import os

load_dotenv()

db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "northwind.db")
if not os.path.exists(db_path):
    print("[INFO] Setting up Northwind database...")
    setup_northwind_database()

def main():
    print("\n" + "="*60)
    print("GROK RESEARCH AGENT")
    print("="*60)
    print("\nChoose provider:")
    print("1. xAI (Direct API)")
    print("2. Azure AI Foundry (MSAL Authentication)")

    choice = input("\nEnter choice (1 or 2): ").strip()

    if choice == "1":
        provider = "xai"
        model = "grok-4-fast-reasoning"
        print(f"\n[INFO] Using xAI with model {model}")
    elif choice == "2":
        provider = "azure"
        model = "grok-4-fast-reasoning"
        print(f"\n[INFO] Using Azure AI Foundry with MSAL authentication")
    else:
        print("Invalid choice. Exiting.")
        return

    agent = GrokResearchAgent(
        provider=provider,
        model=model,
        max_iterations=100,
        verbose=True
    )

    agent.register_tool(
        name="web_search",
        description="Search the web for information",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query"
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of results to return",
                    "default": 5
                }
            },
            "required": ["query"]
        },
        function=web_search
    )

    agent.register_tool(
        name="calculate",
        description="Perform mathematical calculations",
        parameters={
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate"
                }
            },
            "required": ["expression"]
        },
        function=calculate
    )

    agent.register_tool(
        name="query_database",
        description="Execute SQL queries on the Northwind database (SQLite). Available tables: Categories, Products, Customers, Orders, OrderDetails",
        parameters={
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "SQL query to execute (SELECT statements only for safety)"
                }
            },
            "required": ["query"]
        },
        function=query_database
    )

    research_question = input("\nEnter your research question: ").strip()

    if not research_question:
        print("No question provided. Exiting.")
        return

    result = agent.research(research_question)

if __name__ == "__main__":
    main()
