"""Scrape full job descriptions from job posting URLs."""

import httpx
from bs4 import BeautifulSoup

_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "DNT": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "Cache-Control": "max-age=0",
}

# Site-specific selectors: list of CSS selectors to try, in order.
_SITE_SELECTORS: dict[str, list[str]] = {
    "linkedin.com": [
        "div.description__text",
        "div.show-more-less-html__markup",
        "section.description",
    ],
    "indeed.com": [
        "div#jobDescriptionText",
        "div.jobsearch-JobComponent-description",
    ],
    "glassdoor.com": [
        "div.jobDescriptionContent",
        "div[class*='JobDetails']",
    ],
}


def _match_site(url: str) -> list[str] | None:
    """Return site-specific selectors if URL matches a known site."""
    for domain, selectors in _SITE_SELECTORS.items():
        if domain in url:
            return selectors
    return None


def _extract_text(html: str, url: str) -> tuple[str, str, str]:
    """Extract title, company, and description from HTML.

    Returns (title, company, description).
    """
    soup = BeautifulSoup(html, "html.parser")

    # Remove script/style noise
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()

    # Title: try og:title, then <title>, then <h1>
    title = ""
    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        title = og_title["content"].strip()
    elif soup.title and soup.title.string:
        title = soup.title.string.strip()
    elif soup.h1:
        title = soup.h1.get_text(strip=True)

    # Company: try og:site_name or common meta
    company = ""
    og_site = soup.find("meta", property="og:site_name")
    if og_site and og_site.get("content"):
        company = og_site["content"].strip()

    # Description: try site-specific selectors first
    description = ""
    site_selectors = _match_site(url)
    if site_selectors:
        for sel in site_selectors:
            el = soup.select_one(sel)
            if el:
                description = el.get_text(separator="\n", strip=True)
                break

    # Fallback: largest text block in <main>, <article>, or <body>
    if not description:
        for container_tag in ["main", "article", "body"]:
            container = soup.find(container_tag)
            if not container:
                continue
            # Find the div with the most text
            divs = container.find_all(["div", "section"])
            if divs:
                best = max(divs, key=lambda d: len(d.get_text(strip=True)))
                text = best.get_text(separator="\n", strip=True)
                if len(text) > 200:
                    description = text
                    break

    if not description:
        description = soup.get_text(separator="\n", strip=True)[:5000]

    return title, company, description


async def scrape_job_description(url: str) -> dict[str, str]:
    """Fetch and parse a job posting URL.

    Returns dict with keys: title, company, description.
    """
    async with httpx.AsyncClient(
        headers=_HEADERS,
        follow_redirects=True,
        timeout=15.0,
    ) as client:
        resp = await client.get(url)
        if resp.status_code in (401, 403):
            # Site is blocking scraping — return empty so frontend can
            # fall back to the description from the search results.
            return {
                "title": "",
                "company": "",
                "description": "",
                "blocked": True,
            }
        resp.raise_for_status()

    title, company, description = _extract_text(resp.text, url)

    return {
        "title": title,
        "company": company,
        "description": description,
    }
