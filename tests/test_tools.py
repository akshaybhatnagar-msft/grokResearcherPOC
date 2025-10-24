"""Tests for tools module."""
import os
import sys
import pytest
from unittest.mock import Mock, patch, MagicMock
import sqlite3

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from tools import web_search, calculate, query_database, read_document


class TestWebSearch:
    """Tests for web_search function."""

    @patch('tools.GoogleSearch')
    def test_web_search_success(self, mock_google_search, mock_env_vars, sample_serpapi_response):
        """Test successful web search."""
        mock_search_instance = Mock()
        mock_search_instance.get_dict.return_value = sample_serpapi_response
        mock_google_search.return_value = mock_search_instance

        result = web_search("test query", num_results=5)

        assert "Search results for 'test query'" in result
        assert "Test Result 1" in result
        assert "Test Result 2" in result
        assert "https://example.com/1" in result
        mock_google_search.assert_called_once()

    def test_web_search_no_api_key(self, monkeypatch):
        """Test web search without API key."""
        monkeypatch.delenv("SERPAPI_API_KEY", raising=False)
        result = web_search("test query")
        assert "Error: SERPAPI_API_KEY not set" in result

    @patch('tools.GoogleSearch')
    def test_web_search_api_error(self, mock_google_search, mock_env_vars):
        """Test web search with API error."""
        mock_search_instance = Mock()
        mock_search_instance.get_dict.return_value = {"error": "API rate limit exceeded"}
        mock_google_search.return_value = mock_search_instance

        result = web_search("test query")
        assert "Search API error" in result

    @patch('tools.GoogleSearch')
    def test_web_search_no_results(self, mock_google_search, mock_env_vars):
        """Test web search with no results."""
        mock_search_instance = Mock()
        mock_search_instance.get_dict.return_value = {"organic_results": []}
        mock_google_search.return_value = mock_search_instance

        result = web_search("test query")
        assert "No results found" in result

    @patch('tools.GoogleSearch')
    def test_web_search_exception(self, mock_google_search, mock_env_vars):
        """Test web search with exception."""
        mock_google_search.side_effect = Exception("Network error")

        result = web_search("test query")
        assert "Error performing web search" in result
        assert "Network error" in result

    @patch('tools.GoogleSearch')
    def test_web_search_with_num_results(self, mock_google_search, mock_env_vars):
        """Test web search with specific number of results."""
        mock_search_instance = Mock()
        mock_search_instance.get_dict.return_value = {
            "organic_results": [
                {"title": f"Result {i}", "snippet": f"Snippet {i}", "link": f"https://example.com/{i}"}
                for i in range(10)
            ]
        }
        mock_google_search.return_value = mock_search_instance

        result = web_search("test query", num_results=3)

        # Should only show 3 results
        assert "Result 0" in result
        assert "Result 1" in result
        assert "Result 2" in result
        # But not the 4th result
        assert "Result 3" not in result


class TestCalculate:
    """Tests for calculate function."""

    def test_calculate_simple_addition(self):
        """Test simple addition."""
        result = calculate("2 + 2")
        assert result == "4"

    def test_calculate_subtraction(self):
        """Test subtraction."""
        result = calculate("10 - 3")
        assert result == "7"

    def test_calculate_multiplication(self):
        """Test multiplication."""
        result = calculate("5 * 6")
        assert result == "30"

    def test_calculate_division(self):
        """Test division."""
        result = calculate("20 / 4")
        assert result == "5.0"

    def test_calculate_complex_expression(self):
        """Test complex mathematical expression."""
        result = calculate("(10 + 5) * 2 - 3")
        assert result == "27"

    def test_calculate_with_functions(self):
        """Test calculation with allowed functions."""
        result = calculate("max(10, 20, 5)")
        assert result == "20"

        result = calculate("min(10, 20, 5)")
        assert result == "5"

        result = calculate("abs(-10)")
        assert result == "10"

        result = calculate("round(3.7)")
        assert result == "4"

    def test_calculate_with_pow(self):
        """Test calculation with power function."""
        result = calculate("pow(2, 3)")
        assert result == "8"

    def test_calculate_invalid_expression(self):
        """Test calculation with invalid expression."""
        result = calculate("invalid expression")
        assert "Calculation error" in result

    def test_calculate_division_by_zero(self):
        """Test division by zero."""
        result = calculate("10 / 0")
        assert "Calculation error" in result

    def test_calculate_security_eval_restriction(self):
        """Test that dangerous operations are blocked."""
        # Should not be able to use __import__ or other dangerous operations
        result = calculate("__import__('os').system('ls')")
        assert "Calculation error" in result


class TestQueryDatabase:
    """Tests for query_database function."""

    def test_query_database_success(self, temp_sqlite_db, monkeypatch):
        """Test successful database query."""
        # Mock the db_path to use our temporary database
        with patch('tools.os.path.join', return_value=temp_sqlite_db):
            with patch('tools.os.path.exists', return_value=True):
                with patch('tools.os.path.dirname', return_value=''):
                    result = query_database("SELECT * FROM Products")

        assert "Query:" in result
        assert "ProductID" in result
        assert "ProductName" in result
        assert "Test Product" in result

    def test_query_database_no_results(self, temp_sqlite_db):
        """Test database query with no results."""
        with patch('tools.os.path.join', return_value=temp_sqlite_db):
            with patch('tools.os.path.exists', return_value=True):
                with patch('tools.os.path.dirname', return_value=''):
                    result = query_database("SELECT * FROM Products WHERE ProductID = 999")

        assert "returned no rows" in result

    def test_query_database_invalid_sql(self, temp_sqlite_db):
        """Test database query with invalid SQL."""
        with patch('tools.os.path.join', return_value=temp_sqlite_db):
            with patch('tools.os.path.exists', return_value=True):
                with patch('tools.os.path.dirname', return_value=''):
                    result = query_database("INVALID SQL STATEMENT")

        assert "Database error" in result

    def test_query_database_not_found(self, monkeypatch):
        """Test query when database file doesn't exist."""
        fake_db_path = "/nonexistent/path/northwind.db"

        with patch('tools.os.path.join', return_value=fake_db_path):
            with patch('tools.os.path.exists', return_value=False):
                with patch('tools.os.path.dirname', return_value=''):
                    # Mock the import to raise an exception
                    with patch('tools.setup_northwind_database', side_effect=Exception("Setup failed")):
                        result = query_database("SELECT * FROM Products")

        assert "Error: Database not found" in result

    def test_query_database_many_results(self, tmp_path):
        """Test database query with many results (should truncate)."""
        db_path = tmp_path / "test_many.db"
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE Items (
                id INTEGER PRIMARY KEY,
                name TEXT
            )
        """)

        # Insert 100 rows
        for i in range(100):
            cursor.execute("INSERT INTO Items (id, name) VALUES (?, ?)", (i, f"Item {i}"))

        conn.commit()
        conn.close()

        with patch('tools.os.path.join', return_value=str(db_path)):
            with patch('tools.os.path.exists', return_value=True):
                with patch('tools.os.path.dirname', return_value=''):
                    result = query_database("SELECT * FROM Items")

        # Should indicate there are more rows
        assert "more rows" in result


class TestReadDocument:
    """Tests for read_document function."""

    def test_read_document(self):
        """Test read_document function."""
        result = read_document("doc123")
        assert "doc123" in result
        assert "Document text would go here" in result

    def test_read_document_different_ids(self):
        """Test read_document with different document IDs."""
        result1 = read_document("abc")
        result2 = read_document("xyz")

        assert "abc" in result1
        assert "xyz" in result2
        assert result1 != result2
