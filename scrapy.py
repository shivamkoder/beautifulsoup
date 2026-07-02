"""
Title Scraper
-------------
Fetches a webpage and extracts its <title> tag content.
Optionally also pulls heading tags (h1-h6) if you want a broader
sense of "titles" on the page.

Usage:
    python title_scraper.py
    (then enter a URL when prompted)

    or

    python title_scraper.py https://example.com
"""

import sys
import requests
from bs4 import BeautifulSoup


def fetch_html(url: str) -> str:
    """Fetch raw HTML from a URL, raising a clear error on failure."""
    headers = {
        # Some sites block requests without a browser-like User-Agent
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    return response.text


def get_title_tag(soup: BeautifulSoup) -> str | None:
    """Return the page's <title> tag text, if present."""
    title_tag = soup.find("title")
    return title_tag.get_text(strip=True) if title_tag else None


def get_heading_tags(soup: BeautifulSoup) -> dict[str, list[str]]:
    """Return all heading tags (h1-h6) grouped by tag name."""
    headings = {}
    for level in range(1, 7):
        tag_name = f"h{level}"
        found = [h.get_text(strip=True) for h in soup.find_all(tag_name)]
        if found:
            headings[tag_name] = found
    return headings


def normalize_url(url: str) -> str:
    """Add https:// if the user forgot the scheme."""
    url = url.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    return url


def main():
    # Accept URL from command line arg, or prompt the user
    if len(sys.argv) > 1:
        raw_url = sys.argv[1]
    else:
        raw_url = input("Enter a URL to scrape: ")

    url = normalize_url(raw_url)

    try:
        html = fetch_html(url)
    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch {url}: {e}")
        sys.exit(1)

    soup = BeautifulSoup(html, "html.parser")

    print(f"\nResults for: {url}\n" + "-" * 40)

    # Main page <title>
    title = get_title_tag(soup)
    print(f"<title> tag: {title if title else 'Not found'}")

    # Bonus: heading tags, since people often mean these too
    headings = get_heading_tags(soup)
    if headings:
        print("\nHeading tags found:")
        for tag, texts in headings.items():
            for text in texts:
                print(f"  <{tag}>: {text}")
    else:
        print("\nNo heading tags (h1-h6) found.")


if __name__ == "__main__":
    main()
