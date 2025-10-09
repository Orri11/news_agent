from agents import function_tool, FunctionTool
from openai import OpenAI
from typing import List, Union, Dict
import feedparser
import requests
import hashlib
from bs4 import BeautifulSoup
from datetime import datetime
import json
from pathlib import Path

from app import feeds
import os
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
memory_file = Path("article_memory.json")


@function_tool
def list_feed_groups() -> list:
    """
    Return a list of feed-group variable names exported from feeds.py (e.g. ['news_dict','tech_dict']).
    """
    return [name for name, val in vars(feeds).items() if name.endswith("_dict") and isinstance(val, dict)]

@function_tool
def rss_handler(source_list: list[str]):
    """
    Fetches RSS feeds from multiple sources.
    """

    # Normalize input: accept a Python list or a JSON-array string.
    # If model/runner returned JSON text, parse it
    if isinstance(source_list, str):
        try:
            source_list = json.loads(source_list)
        except json.JSONDecodeError:
            raise TypeError("rss_handler expects a Python list or a JSON array string (e.g. '[\"news_dict\"]')")
    if not isinstance(source_list, list):
        raise TypeError("rss_handler expects a list of dicts or strings")

     # Resolve input into mapping name -> url
    resolved_dict = {}
    for item in source_list:
        if isinstance(item, str):
            # try exact attribute name, then name + "_dict"
            candidate = getattr(feeds, item, None) or getattr(feeds, f"{item}_dict", None)
            if isinstance(candidate, dict):
                resolved_dict.update(candidate)
                continue
            else:
                # unknown string: ignore
                continue
        if isinstance(item, dict):
            #  treat dict as mapping name->url
            resolved_dict.update(item)
            continue
        # ignore other types

    article_list = []

    for source_name, rss_url in resolved_dict.items():
        try:
            feed = feedparser.parse(rss_url)
        except Exception:
        # Skip this source if feed can't be parsed
            continue
        for entry in feed.entries:
            # Skip entries that don't have summary, link, or title.
            if not (hasattr(entry, "title") and (hasattr(entry, "link") or hasattr(entry, "id"))):
                continue

            summary = getattr(entry, "summary", "") or getattr(entry, "description", "")
            link = getattr(entry, "link", "") 
            title = getattr(entry, "title", "").strip()


            if hasattr(entry, "published_parsed") and entry.published_parsed is not None:
                dt = datetime(*entry.published_parsed[0:5])
                entry_published = dt.strftime("%Y-%m-%d %H:%M")
            else:
                entry_published = None
            # Unique stable identifier for each entry, for tracking purposes
            key_string = f"{getattr(entry, 'id', '') or link}|{title[0:40]}|{entry_published or ''}"
            entry_id = hashlib.sha256(key_string.encode("utf-8")).hexdigest()

            article_list.append({
                "source": source_name,
                "title": title,
                "summary": summary,
                "link": link,
                "date": entry_published,
                "id": entry_id
            })
            

    return article_list


@function_tool  
def filter_articles(articles_list, keyword, num_articles):
    """
    Filters articles and returns the ones most relevant to the given keyword.
    """

    if not isinstance(num_articles, int):
        try:
            num_articles = int(num_articles)
        except (ValueError, TypeError):
            raise TypeError("num_articles must be an integer or numeric string")

    # Convert num_articles to string if needed
    if isinstance(num_articles, int):
        num_articles = str(num_articles)
        

    # Convert to ID-based dictionary for more accurate gpt handling

    articles_by_id = {
        id: {"source": article["source"], "title": article["title"], "summary": article["summary"], 
             "link": article["link"], "date": article["date"], "content_id": article["id"]}
        for id, article in enumerate(articles_list, start=1)
    }

    filter_prompt_content = ""
    for article_id, details in articles_by_id.items():
        filter_prompt_content += f"Article ID: {article_id}\n\
                            Title: {details['title']}\n\
                            Summary: {details['summary']}\n\n"

        response = client.chat.completions.create(
        model="gpt-5-mini-2025-08-07",
        messages=[
            {"role": "system", "content": (f"You are a helpful assistant that filters and selects the most relevant articles. "
                                           f"Always analyze each article's summary and title carefully. "
                                           f"Your task is only to identify and return the most relevant articles to the given keyword."
                                           f"Return only chosen articles' IDs exactly as they appear in the input, separated by comas. "
                                           f"No explanations, and do not modify the titles when returning. Do not invent articles or modify their content. "
                                           f"If fewer than {num_articles} relevant articles exist, return as many as possible. "
                                           f"If the analysis shows that two or more articles are about the same topic, return only one and discard the others " )},
            {"role": "user", "content": f" Keyword : {keyword}\n\n"
                                        f"Here are the articles:\n\n{filter_prompt_content}\n\n"
                                        f"Return only the IDs of the {num_articles} articles most relevant to {keyword}" }
        ],
    
    )
        
    chosen_ids = [int(id.strip()) for id in response.choices[0].message.content.split(',')]

    chosen_articles = [articles_by_id[id] for id in chosen_ids]


    return chosen_articles

@function_tool
def scrape_full_article(url: str) -> str:
    '''
    Scrapes the full article from a given URL
    Returns the full article text.
    '''

    # Fetch the HTML content of the page
    response = requests.get(url)
    html_text = response.text
    parsed_html = BeautifulSoup(html_text, 'html.parser')

    # Define possible selectors for the main content
    selectors = [ "article","main","div.article-body","div.article-content","div.post-body","div.entry-content"]
    for selector in selectors:
        article_body = parsed_html.select_one(selector)
        if article_body:
            text = article_body.get_text(separator="\n").strip()
            return text
    return None

@function_tool
def retrive_full_articles(article_list):
    """
    Retrieves the full text of articles using their links.
    """
    full_articles = []
    for article in article_list:
        full_text = scrape_full_article(article['link'])
        if full_text is None:
            # skip this article if full text couldn't be retrieved
            continue
        article['article_body'] = full_text
        full_articles.append(article)

    return full_articles

@function_tool
def summarize_articles(chosen_article):
    """Summarizes the chosen articles."""
    summarize_prompt_content = ""
    for i, article in enumerate(chosen_article):
        summarize_prompt_content += f"Article_{i}: \n"\
                                    f"Title: {article['title']}\n"\
                                    f"Abstract: {article['summary']}\n"\
                                    f"Full body: {article['article_body']}\n\n"


    summaries = []
    response = client.chat.completions.create(
        model="gpt-5-mini-2025-08-07",
        messages=[
            {"role": "system", "content": (f"You are a professional article summarizer. For each article you receive, your task is to: "      
                                            f"1. Generate a headline that conveys the main idea/topic of the article. "
                                            f" - The headline should be concise, between 1 and 2 sentences. "
                                            f"- The headline length must not exceed 20 tokens. "
                                            f"2. Generate a summary of the article with the most important details. "
                                            f" - The summary should be clear and informative. "
                                            f"- IMPORTANT: The summary length must EXACTLY between 150 - 200 tokens," 
                                            f" If your summary is too short, add more details, context, or examples. "
                                            f" If your summary is too long, be more concise but stay within the range. " 
                                            f"Return a JSON array where each object has: 'headline' and 'summary' field. "
                                            f"Each object corresponds to one article in the order provided. Do not add explanations or extra text. "
                                            f"The input title and abstract are provided for context, consider them when creating the headline " 
                                            f"and summary, but do not copy them. They are created by summarizing the full body")},
            {"role": "user", "content": f"Here are the articles:\n\n{summarize_prompt_content}\n"
                                        f"Return a JSON array with the headline and summary for each article." }
        ],            
    )

    # Read Json file
    responses_json = json.loads(response.choices[0].message.content)
    for article_summary in responses_json:
        summaries.append({
            "headline": article_summary['headline'], 
            "summary": article_summary['summary']
        })
    return summaries

### Persistent memory functions for tracking seen articles ###

@function_tool
def get_seen_article_ids() -> list:
    if not memory_file.exists():
        return []
    try:
        data = json.loads(memory_file.read_text())
        return [str(x) for x in data] if isinstance(data, list) else []
    except Exception:
        return []
    
@function_tool
def reset_article_memory() -> str:
    try:
        memory_file.write_text("[]", encoding="utf-8")
        return "Article memory reset. All articles can be selected again."
    except Exception as e:
        return f" Failed to reset memory: {e}"






def rss_handler_testing(source_list: list[str]):
    """
    Fetches RSS feeds from multiple sources.
    """

    # Normalize input: accept a Python list or a JSON-array string.
    # If model/runner returned JSON text, parse it
    if isinstance(source_list, str):
        try:
            source_list = json.loads(source_list)
        except json.JSONDecodeError:
            raise TypeError("rss_handler expects a Python list or a JSON array string (e.g. '[\"news_dict\"]')")
    if not isinstance(source_list, list):
        raise TypeError("rss_handler expects a list of dicts or strings")

     # Resolve input into mapping name -> url
    resolved_dict = {}
    for item in source_list:
        if isinstance(item, str):
            # try exact attribute name, then name + "_dict"
            candidate = getattr(feeds, item, None) or getattr(feeds, f"{item}_dict", None)
            if isinstance(candidate, dict):
                resolved_dict.update(candidate)
                continue
            else:
                # unknown string: ignore
                continue
        if isinstance(item, dict):
            #  treat dict as mapping name->url
            resolved_dict.update(item)
            continue
        # ignore other types

    article_list = []

    for source_name, rss_url in resolved_dict.items():
        try:
            feed = feedparser.parse(rss_url)
        except Exception:
        # Skip this source if feed can't be parsed
            continue
        for entry in feed.entries:
            # Skip entries that don't have summary, link, or title.
            if not (hasattr(entry, "title") and (hasattr(entry, "link") or hasattr(entry, "id"))):
                continue

            summary = getattr(entry, "summary", "") or getattr(entry, "description", "")
            link = getattr(entry, "link", "") 
            title = getattr(entry, "title", "").strip()


            if hasattr(entry, "published_parsed") and entry.published_parsed is not None:
                dt = datetime(*entry.published_parsed[0:5])
                entry_published = dt.strftime("%Y-%m-%d %H:%M")
            else:
                entry_published = None
            # Unique stable identifier for each entry, for tracking purposes
            key_string = f"{getattr(entry, 'id', '') or link}|{title[0:40]}|{entry_published or ''}"
            entry_id = hashlib.sha256(key_string.encode("utf-8")).hexdigest()

            article_list.append({
                "source": source_name,
                "title": title,
                "summary": summary,
                "link": link,
                "date": entry_published,
                "id": entry_id
            })
            

    return article_list

def filter_articles_testing(articles_list, keyword, num_articles):
    """
    Filters articles and returns the ones most relevant to the given keyword.
    """

    if not isinstance(num_articles, int):
        try:
            num_articles = int(num_articles)
        except (ValueError, TypeError):
            raise TypeError("num_articles must be an integer or numeric string")

    
    # Convert num_articles to string if needed
    if isinstance(num_articles, int):
        num_articles = str(num_articles)
        

    # Convert to ID-based dictionary for more accurate gpt handling

    articles_by_id = {
        id: {"source": article["source"], "title": article["title"], "summary": article["summary"], 
             "link": article["link"], "date": article["date"], "content_id": article["id"]}
        for id, article in enumerate(articles_list, start=1)
    }

    filter_prompt_content = ""
    for article_id, details in articles_by_id.items():
        filter_prompt_content += f"Article ID: {article_id}\n\
                            Title: {details['title']}\n\
                            Summary: {details['summary']}\n\n"

        response = client.chat.completions.create(
        model="gpt-5-mini-2025-08-07",
        messages=[
            {"role": "system", "content": (f"You are a helpful assistant that filters and selects the most relevant articles. "
                                           f"Always analyze each article's summary and title carefully. "
                                           f"Your task is only to identify and return the most relevant articles to the given keyword."
                                           f"Return only chosen articles' IDs exactly as they appear in the input, separated by comas. "
                                           f"No explanations, and do not modify the titles when returning. Do not invent articles or modify their content. "
                                           f"If fewer than {num_articles} relevant articles exist, return as many as possible. "
                                           f"If the analysis shows that two or more articles are about the same topic, return only one and discard the others " )},
            {"role": "user", "content": f" Keyword : {keyword}\n\n"
                                        f"Here are the articles:\n\n{filter_prompt_content}\n\n"
                                        f"Return only the IDs of the {num_articles} articles most relevant to {keyword}" }
        ],
    
    )
        
    chosen_ids = [int(id.strip()) for id in response.choices[0].message.content.split(',')]

    chosen_articles = [articles_by_id[id] for id in chosen_ids]


    return chosen_articles