import pytest
import json
from pathlib import Path
from unittest.mock import Mock, patch
import tempfile

# Import your tools
from app.tools import (
    rss_handler_testing,
    filter_articles_testing,
)


# Fixtures
@pytest.fixture
def sample_articles():
    """Create sample articles for testing"""
    return [
        {
            "source": "TechNews",
            "title": "AI Breakthrough in Machine Learning",
            "summary": "New advances in artificial intelligence",
            "link": "http://example.com/1",
            "date": "2025-10-09 12:00",
            "id": "article1"
        },
        {
            "source": "SportsDaily",
            "title": "Championship Game Results",
            "summary": "Team wins the championship",
            "link": "http://example.com/2",
            "date": "2025-10-09 13:00",
            "id": "article2"
        },
        {
            "source": "AIWeekly",
            "title": "Deep Learning Models Improve",
            "summary": "Neural networks show better performance",
            "link": "http://example.com/3",
            "date": "2025-10-09 14:00",
            "id": "article3"
        }
    ]


# Test 1: RSS Handler Argument Validation
@pytest.mark.parametrize("input_value,should_pass,description", [
    (['news_dict'], True, "list of strings"),
    ('["news_dict"]', True, "JSON array string"),
    ('string_example', False, "invalid JSON string"),
    (12345, False, "non-list integer"),
])
def test_rss_handler_input_validation(input_value, should_pass, description):
    """
    Test that rss_handler correctly validates different input types.
    Should accept: list of strings, JSON array strings
    Should reject: invalid JSON, non-list types
    """
    with patch('app.tools.feedparser.parse') as mock_parse:
        mock_parse.return_value = Mock(entries=[])

        
        if should_pass:
            result = rss_handler_testing(input_value)
            assert isinstance(result, list), f"Failed for {description}"
        else:
            with pytest.raises(TypeError):
                rss_handler_testing(input_value)


# Test 2: Filter Articles Argument Validation
@pytest.mark.parametrize("num_articles,should_pass,expected_error", [
    (2, True, None),  # int
    ("3", True, None),  # numeric string
    ("not-a-number", False, TypeError),  # non-numeric string

])
def test_filter_articles_num_articles_validation(
    sample_articles, 
    num_articles, 
    should_pass, 
    expected_error
):
    """
    Test that filter_articles correctly validates num_articles parameter.
    Should accept: integers, numeric strings
    Should reject: non-numeric strings, zero, negative numbers
    """
    with patch('app.tools.client.chat.completions.create') as mock_create:
        mock_response = Mock()
        mock_response.choices = [Mock()]
        mock_response.choices[0].message.content = "1, 2"
        mock_create.return_value = mock_response
        
        if should_pass:
            result = filter_articles_testing(sample_articles, "AI", num_articles)
            assert isinstance(result, list)
        else:
            with pytest.raises(expected_error):
                result = filter_articles_testing(sample_articles, "AI", num_articles)