import requests
from urllib.parse import urlparse

def resolve_redirects(url):
    """
    Follows HTTP redirects and returns the final URL.
    Returns None if the URL is unreachable.
    """
    try:
        response = requests.head(
            url,
            allow_redirects=True,  # Follow redirects
            timeout=5,            # 5-second timeout
            headers={'User-Agent': 'Mozilla/5.0'}  # Some sites block default User-Agent
        )
        return response.url
    except (requests.RequestException, Exception) as e:
        print(f"⚠️ Failed to resolve {url}: {str(e)}")
        return None

# Your input URLs
input_urls = [
    "Your",
    "URLS",
    "Example.com"
]

# Resolve all URLs
resolved_urls = {}
for url in input_urls:
    final_url = resolve_redirects(url)
    if final_url:
        resolved_urls[url] = final_url

# Print results
print("🔄 Original → Final URL:")
for original, final in resolved_urls.items():
    print(f"{original} → {final}")

# Optional: Save to a CSV
import csv
with open("resolved_urls.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Original URL", "Final URL"])
    writer.writerows(resolved_urls.items())
