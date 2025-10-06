import pytest
from unittest.mock import patch, MagicMock
from app.agent import news_agent
from app.tools import filter_articles

agent = news_agent

# Mock articles that match filter_articles' expected structure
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

@pytest.mark.non_llm
def test_filter_articles_selection():
    """
    Test filter_articles with mocked LLM response.
    """
    # Patch the LLM client to return deterministic chosen IDs
    with patch("tools.client.chat.completions.create") as mock_llm:
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "1,2"  # deterministic choice
        mock_llm.return_value = mock_response

        # Call the tool
        filtered = filter_articles(mock_articles, keyword="AI", num_articles=2)

        # Assertions
        assert isinstance(filtered, list)
        assert len(filtered) == 2
        for article in filtered:
            assert "title" in article
            assert "summary" in article
            # Ensure only chosen IDs returned
            assert article["content_id"] in [1, 2]

@pytest.mark.non_llm
def test_feed_group_selection():
    """
    Ensure agent selects valid feed groups.
    """
    feed_groups = agent.list_feed_groups()
    selected_groups = agent.select_feed_groups("technology")

    assert isinstance(selected_groups, list)
    assert 1 <= len(selected_groups) <= 2
    for g in selected_groups:
        assert g in feed_groups