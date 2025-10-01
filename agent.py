from agents import Agent
from tools import *

news_agent = Agent(
    name="NewsAgent",
    instructions="You are a helpful news assistant. " \
    "Use the tools to fetch and summarize articles.",
    tools=[rss_handler, filter_articles, scrape_full_article, summarize_articles]
)