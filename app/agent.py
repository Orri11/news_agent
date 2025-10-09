import os
from agents import Agent
from agents import Runner
from openai import OpenAI
from dotenv import load_dotenv
from app.tools import *


load_dotenv()


news_agent = Agent(
    name="NewsAgent",
    model="gpt-5-mini-2025-08-07",
    instructions= ("You are a helpful news assistant. Your job is to fetch and summarize for the user" \
    "summaries of articles/blog posts that match his desired interest. " \
    "Follow this flow exactly:\n" \
        "1) Call list_feed_groups() (no arguments). Choose the single feed group that is the most relevant to the user's interest." \
        "Each group contains multiple sources from the same area (e.g. news,sports). You can choose only one group per prompt." \
        "If the user provides more than one interest, you refer only to the first interest mentioned." \
        "If the user provides no interest, your default interest is 'recent news'.\n" \
        "You always proceed to the next step after choosing the feed group(s)." \
        "No matter what the prompt is, you continue with the full process of fetching, filtering, and summarizing articles." \
        "If you cannot detect the user's interest or number of articles in the prompt, you proceed with the default settings -"\
        "interest default is 'recent news' and number of articles default is 3 articles.\n"
        "Do not ask additional questions after the user's prompt. Always perform the full flow after a prompt\n"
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
        "When the user provides a number of articles, ensure you return exactly that number of articles." \
        "Make sure you show the output exactly as it is formated from the summarize_articles tool, in the form" \
        "of Headline: {headline}\n Summary: {summary for each article."
    ) ,
    tools=[list_feed_groups,rss_handler, scrape_full_article, get_seen_article_ids]
)




def main():
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    runner = Runner()
    
    first_run = True
    
    while True:
        if first_run:
            user_query = input("Hey there, I'm your news agent. Ask me about the news in your desired area of interest "
                               "and I will fetch and summarize relevant articles for you! "
                               "(or type 'quit' to exit): ")
            first_run = False
        else:
            user_query = input("\nWould you like more articles about any other topic? (or type 'quit' to exit): ")
        
        if user_query.lower() in ["quit", "exit"]:
            print("Goodbye 👋")
            break
        
        response = runner.run_sync(news_agent, user_query)
        print("\nHere are the most relevant articles for you:\n", response.final_output, "\n")

if __name__ == "__main__":
    main()