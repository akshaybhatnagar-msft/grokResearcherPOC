import os
import sqlite3
from serpapi import GoogleSearch

def web_search(query: str, num_results: int = 5) -> str:
    api_key = os.getenv("SERPAPI_API_KEY")

    if not api_key or api_key == "your_serpapi_key_here":
        return "Error: SERPAPI_API_KEY not set in .env file. Get your key from https://serpapi.com/"

    try:
        params = {
            "q": query,
            "api_key": api_key,
            "num": num_results,
            "engine": "google"
        }

        search = GoogleSearch(params)
        results = search.get_dict()

        if "error" in results:
            return f"Search API error: {results['error']}"

        organic_results = results.get("organic_results", [])

        if not organic_results:
            return f"No results found for query: {query}"

        formatted_results = [f"Search results for '{query}':\n"]

        for i, result in enumerate(organic_results[:num_results], 1):
            title = result.get("title", "No title")
            snippet = result.get("snippet", "No description")
            link = result.get("link", "")

            formatted_results.append(f"{i}. {title}")
            formatted_results.append(f"   {snippet}")
            formatted_results.append(f"   URL: {link}\n")

        return "\n".join(formatted_results)

    except Exception as e:
        return f"Error performing web search: {str(e)}"


def query_database(query: str) -> str:
    db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "northwind.db")

    if not os.path.exists(db_path):
        try:
            from setup_northwind_db import setup_northwind_database
            db_path = setup_northwind_database()
        except Exception as e:
            return f"Error: Database not found and failed to create it: {str(e)}"

    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(query)
        results = cursor.fetchall()
        columns = [description[0] for description in cursor.description]

        conn.close()

        if not results:
            return "Query executed successfully but returned no rows."

        formatted_results = [f"Query: {query}\n"]
        formatted_results.append(" | ".join(columns))
        formatted_results.append("-" * 80)

        for row in results[:50]:
            formatted_results.append(" | ".join(str(val) for val in row))

        if len(results) > 50:
            formatted_results.append(f"\n... and {len(results) - 50} more rows")

        return "\n".join(formatted_results)

    except sqlite3.Error as e:
        return f"Database error: {str(e)}\nQuery: {query}"
    except Exception as e:
        return f"Error executing query: {str(e)}"


def calculate(expression: str) -> str:
    try:
        result = eval(expression, {"__builtins__": {}}, {
            "abs": abs, "round": round, "min": min, "max": max,
            "sum": sum, "len": len, "pow": pow
        })
        return str(result)
    except Exception as e:
        return f"Calculation error: {str(e)}"


def read_document(document_id: str) -> str:
    return f"Contents of document {document_id}: [Document text would go here]"
