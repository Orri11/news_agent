import pytest
from unittest.mock import patch, MagicMock
from app.agent import news_agent
from app.tools import filter_articles as filter_articles_fn

agent = news_agent

# Mock articles for deterministic testing
mock_articles = [
    {
        "id": 1,
        "source": "TechCrunch",
        "title": "New AI Model Released",
        "summary": "A cutting-edge AI model has been released to the public.",
        "link": "http://techcrunch.com/ai-model",
        "date": "2025-10-01",
        "content_id": 1
    },
    {
        "id": 2,
        "source": "Wired",
        "title": "AI in Healthcare",
        "summary": "AI is transforming healthcare with new diagnostic tools.",
        "link": "http://wired.com/ai-healthcare",
        "date": "2025-10-02",
        "content_id": 2
    },
    {
        "id": 3,
        "source": "TechRadar",
        "title": "Startup Raises Funding for Robotics",
        "summary": "A robotics startup raised $50M in funding.",
        "link": "http://techradar.com/robotics-funding",
        "date": "2025-10-03",
        "content_id": 3
    }
]

@pytest.mark.regression
def test_filter_articles_deterministic():
    """
    Regression test: filter_articles should always return the same articles for a given input.
    """

    # Mock deterministic LLM output
    mock_client = MagicMock()
    mock_response = MagicMock()
    mock_response.choices[0].message.content = "1,2"
    mock_client.chat.completions.create.return_value = mock_response

    first_call = filter_articles_fn(
        mock_articles,
        keyword="AI",
        num_articles=2,
        client=mock_client  
    )


    second_call = filter_articles_fn(
        mock_articles,
        keyword="AI",
        num_articles=2,
        client=mock_client 
    )

    # Both calls should return exactly the same articles
    assert first_call == second_call, "filter_articles output changed between calls!"

    # Ensure returned articles match mocked LLM IDs
    returned_ids = [article["content_id"] for article in first_call]
    assert returned_ids == [1, 2], f"Unexpected article IDs returned: {returned_ids}"

