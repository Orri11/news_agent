import pytest
from deepeval.metrics import AnswerRelevancyMetric
from agents import Runner
from app.agent import news_agent

# Initialize agent and DeepEval relevancy metric
agent = news_agent
runner = Runner()
relevancy_metric = AnswerRelevancyMetric(threshold=0.7)  # 0.7 = relevance threshold

@pytest.mark.llm
def test_summary_relevance():
    """
    LLM-based DeepEval metric: ensure summaries returned by news_agent
    are relevant to the user's interest.
    """
    query = "Summarize two articles about artificial intelligence."
    response = runner.run_sync(news_agent, query)

    # Ensure output is a list of dicts
    assert isinstance(response, list), f"Expected list, got {type(response)}"
    assert all(isinstance(item, dict) for item in response), "All items should be dicts"

    # Ensure the number of articles matches user request
    assert len(response) == query["num_articles"], \
        f"Expected {query['num_articles']} articles, got {len(response)}"

    # Extract summaries for relevance evaluation
    summaries = [item["summary"] for item in response]

    # Evaluate each summary using DeepEval
    for summary in summaries:
        score = relevancy_metric.evaluate(input="artificial intelligence", actual_output=summary)
        assert score >= relevancy_metric.threshold, \
            f"Summary below relevance threshold ({score}): {summary}"