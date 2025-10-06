import os
from agents import Agent
from agents import Runner
from openai import OpenAI
from dotenv import load_dotenv
from app.tools import *
#from tools_fixed import build_tools

load_dotenv()
#tools = build_tools() 

news_agent = Agent(
    name="NewsAgent",
    instructions= ("You are a helpful news assistant. Your job is to fetch and summarize for the user" \
    "summaries of articles/blog posts that match his desired interest. " \
    "Follow this flow exactly:\n" \
        "1) Call list_feed_groups() (no arguments). Choose feed groups that are the most relevant to the user's interest." \
        "Each group contains multiple sources from the same area (e.g. news,sports). You can choose up to two groups per prompt." \
        "If the user provides more than one interest, choose the two groups that best cover all interests." \
        "If the user provides no interest, your default interest is 'recent news'.\n" \
        "2) Call rss_handler with one argument: a JSON array (list) of feed-group names from feeds.py, " \
        "e.g. [\"news_dict\",\"tech_dict\"]. Do NOT pass raw Python objects." \
        "Take the output of rss_handler as it is (python list object) and pass it to filter_articles as" \
        "the article_list variable\n" \
        "3) Call filter_articles with (articles_list, keyword, num_articles)."
        "the keyword is the user's interest (or default interest as instructed above). num_articles is the number of articles to return." \
        "Set it according to the user's input.If the user provides no number, default to 3 articles." \
        "If the user provides a number larger than 10, set it to 10.\n" \
        "Keep the output python list object and pass it to retrive_full_articles as the articles_list variable." \
        "4) Call retrive_full_articles with the filtered list articles_list variable to fetch full texts." \
        "Use the output python list object full_articles and pass it to summarize_articles\n" \
        "5) Call summarize_articles on the full articles list.\n" \
        "Return only tool calls and their results; do not output article text directly or provide extra commentary." \
        "When the user provides a number of articles, ensure you return exactly that number of articles."
    ) ,
    tools=[list_feed_groups,rss_handler, filter_articles, scrape_full_article, 
           retrive_full_articles, summarize_articles,list_feed_groups, get_seen_article_ids]
    #tools=[list_feed_groups_tool,rss_handler_tool, filter_articles_tool, scrape_full_article_tool, 
           #retrive_full_articles_tool, summarize_articles_tool,list_feed_groups_tool ,get_seen_article_ids_tool ]
)




def main():
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    runner = Runner()

    while True:
        user_query = input("Hey there, I'm your news agent. Askme about the news in your desired area of interest"
                           " And I will fetch and summarize relevant articles for you! "
        "(or type 'quit' to exit): ")
        if user_query.lower() in ["quit", "exit"]:
            print("Goodbye 👋")
            break

        response = runner.run_sync(news_agent, user_query)
        print("\n📰 Agent Response:\n", response.output_text, "\n")

if __name__ == "__main__":
    main()