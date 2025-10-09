import pytest
from deepeval import assert_test
from deepeval.test_case import LLMTestCase
from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric
import re
from agents import Runner
from app.agent import news_agent


agent = news_agent
runner = Runner()
relevancy_metric = AnswerRelevancyMetric(threshold=0.7)  

def test_summary_relevance():
    """
    LLM-based DeepEval metric: ensure summaries returned by news_agent
    are relevant to the user's interest.
    """
    query = "Summarize two articles about artificial intelligence."
    response = runner.run_sync(news_agent, query)
    
    # Convert response to string if it's not already
    response_text = str(response)
    
    # Extract individual summaries from the response
    summaries = extract_summaries(response_text)
    
    assert len(summaries) > 0, "No summaries found in response"
    
    # Evaluate each summary using DeepEval
    for idx, summary_data in enumerate(summaries):
        headline = summary_data.get('headline', '')
        summary = summary_data.get('summary', '')
        
        # Combine headline and summary for evaluation
        full_summary = f"{headline}\n\n{summary}"
        
        # Create test case for DeepEval
        test_case = LLMTestCase(
            input=query,
            actual_output=full_summary,
            context=[query] 
        )
        
        # Test relevancy - ensures the summary is relevant to AI
        relevancy_metric = AnswerRelevancyMetric(
            threshold=0.7,
            model="gpt-5-mini",
            include_reason=True
        )
        
        # Run the evaluation
        relevancy_metric.measure(test_case)
        
        # Assert the metric passes
        assert_test(
            test_case, 
            [relevancy_metric],
        )
        assert relevancy_metric.score >= 0.7, f"Article {idx + 1} failed relevancy check: {relevancy_metric.reason}"

        print(f" Article {idx + 1} passed relevancy test")
        print(f"  Score: {relevancy_metric.score}")
        print(f"  Reason: {relevancy_metric.reason}\n")



def extract_summaries(response_text: str) -> list[dict]:
    """
    Extract individual summaries from the response text.
    Returns a list of dicts with 'headline' and 'summary' keys.
    """
    summaries = []
    
    
    # Pattern-based extraction: look for headline/summary pairs
    headline_pattern = r'(?:headline|title):\s*(.+?)(?=\n|$)'
    summary_pattern = r'(?:summary|content):\s*(.+?)(?=\n\n|\n(?:headline|title):|$)'
    
    headlines = re.findall(headline_pattern, response_text, re.IGNORECASE | re.DOTALL)
    summary_texts = re.findall(summary_pattern, response_text, re.IGNORECASE | re.DOTALL)
    
    # Pair them up
    for i in range(max(len(headlines), len(summary_texts))):
        summaries.append({
            'headline': headlines[i].strip() if i < len(headlines) else '',
            'summary': summary_texts[i].strip() if i < len(summary_texts) else response_text
        })
    
    # If no patterns matched, treat entire response as one summary
    if not summaries:
        summaries.append({
            'headline': 'Article Summary',
            'summary': response_text
        })
    
    return summaries