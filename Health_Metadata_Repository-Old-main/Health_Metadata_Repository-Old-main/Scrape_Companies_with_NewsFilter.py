from firecrawl import FirecrawlApp
import chromadb as cdb
import time
from pathlib import Path
import json
import asyncio
import requests
import inspect
from typing import List, Dict, Set

chroma_client = cdb.PersistentClient()
collection = chroma_client.get_or_create_collection("Your_ChromaDB_Collection")

app = FirecrawlApp(api_key="Your_API_Key")

urls = [
    "List",
    "Of",
    "URLs",
    "example.com"
    
]

def crawl_and_store(url):
    """Crawl a URL with strict limits on blog/news content"""
    print(f"Starting crawl: {url}")
    
    # Define restricted paths and their limits
    RESTRICTED_PATHS = {
        '/news/': {'limit': 3},
        '/blog/': {'limit': 3},
        '/articles/': {'limit': 3},
        '/posts/': {'limit': 3},
        '/actualités/': {'limit': 3},
        '/noticias/': {'limit': 3},
        '/nieuws/': {'limit': 3},
        '/neuigkeiten/': {'limit': 3},
        '/stories/': {'limit': 3}
    }
    
    # Default crawl parameters
    params = {
        "limit": 35,
        "maxDepth": 3,
        "allowBackwardLinks": False,
        "allowExternalLinks": False,
        "scrapeOptions": {"formats": ['markdown', "html"]},
    }
    
    # Start crawling
    crawl_result = app.crawl_url(url, params=params)
    all_data = crawl_result.get("data", [])
    print(f"Initial pages crawled: {len(all_data)}")

    # --- STRICT POST-PROCESSING ---
    # Separate restricted content from regular pages
    restricted_posts = []
    regular_pages = []
    
    for doc in all_data:
        doc_url = doc.get('metadata', {}).get('url', '').lower()
        is_restricted = False
        
        for path in RESTRICTED_PATHS:
            if path in doc_url:
                is_restricted = True
                break
                
        if is_restricted:
            restricted_posts.append(doc)
        else:
            regular_pages.append(doc)
    
    # Enforce per-category limits
    final_restricted = []
    for path, rules in RESTRICTED_PATHS.items():
        category_posts = [p for p in restricted_posts if path in p.get('metadata', {}).get('url', '').lower()]
        final_restricted.extend(category_posts[:rules['limit']])
        if len(category_posts) > rules['limit']:
            print(f"Enforced limit: Kept {rules['limit']}/{len(category_posts)} from {path}*")
    
    # Combine results (all regular pages + limited restricted content)
    final_data = regular_pages + final_restricted
    print(f"Final count: {len(final_data)} (Regular: {len(regular_pages)}, Restricted: {len(final_restricted)})")

    # --- STORAGE ---
    for doc in final_data:
        page_url = doc.get('metadata', {}).get('url', url)
        text_content = doc.get('markdown', '')
        
        if text_content.strip():
            collection.add(
                documents=[text_content],
                metadatas=[{
                    "source_url": url,
                    "page_url": page_url,
                    "title": doc.get('metadata', {}).get('title', ''),
                    "content_type": "blog" if any(p in page_url.lower() for p in RESTRICTED_PATHS) else "page",
                    "depth": doc.get('depth', 0)
                }],
                ids=[f"page_{hash(page_url)}"]
            )
            print(f"Stored: {page_url}")

    return final_data

def main():
    """Run all crawls """
    for url in urls:
        crawl_and_store(url)
        time.sleep(65)  # Delay between requests (no await needed)

# Run the synchronous function
main()


print("✅ Crawling and storage complete!")

