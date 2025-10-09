import pytest
import json
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric
from deepeval.test_case import LLMTestCase
from agents import Runner
from app.agent import news_agent


def test_news_agent_regression_golden():
    """
    Regression test (golden answer):
    Ensures the NewsAgent produces a stable and relevant summary for a deterministic prompt.
    """

    # Deterministic prompt (same every run)
    query = "Give me 2 recent articles about artificial intelligence."

    # Run the agent synchronously
    response = Runner.run_sync(news_agent, query)
    response_text = str(response).strip()

    golden_answer = (
        "Headline: Top 10 AI Tools That Will Transform Your Content Creation in 2025\n"
        "Summary:A practical roundup of ten AI-driven content tools creators can use in 2025 — covering language models (ChatGPT), visual/design platforms (Canva Magic Studio, MidJourney), video and avatar tools (RunwayML, Synthesia), audio and voice (Descript, ElevenLabs), and marketing/optimization tools (Tribescaler, Clickable, CopyAI). The article describes each tool’s core strengths, typical use cases, pricing tiers, and how these tools can speed workflows and amplify — not replace — human creativity.\n"
        "Headline: Bank of England warns AI stock bubble rivals 2000 dotcom peakn"
        "Summary: he Bank of England warns that equity market valuations — driven by concentration in a few AI-focused giants (notably Nvidia, Microsoft, Apple, Amazon, Meta) — resemble dotcom-era extremes, raising the risk of a sharp correction. The report highlights high valuation metrics and index concentration (about 30% of S&P value from five firms), explains potential spillovers to the financial system, and frames the concern as whether investor expectations for AI-driven profits are outpacing realistic earnings prospects. ."
    )

    # Check that structure and keywords remain stable
    assert "Headline:" in response_text, "Response missing headlines."
    assert "Summary:" in response_text, "Response missing summaries."
    assert any(word in response_text.lower() for word in ["ai", "artificial", "intelligence"]), \
        "Response not relevant to AI topic."

    relevancy_metric = AnswerRelevancyMetric(
        threshold=0.7,
        model="gpt-5-mini",
        include_reason=True
    )

    test_case = LLMTestCase(
        input=query,
        actual_output=response_text,
        expected_output=golden_answer
    )

    relevancy_metric.measure(test_case)

    assert_test(test_case, [relevancy_metric])
    assert relevancy_metric.score >= 0.7, (
        f"Regression relevance too low ({relevancy_metric.score:.2f}). "
        f"Reason: {relevancy_metric.reason}"
    )

    print("Regression test passed!")
