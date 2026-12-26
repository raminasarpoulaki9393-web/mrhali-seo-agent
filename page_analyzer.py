import time
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from requests import RequestException

from crawler.http import make_session

def _meta_content(soup, name=None, prop=None):
    attrs = {"name": name} if name else {"property": prop}
    tag = soup.find("meta", attrs=attrs)
    return (tag.get("content") or "").strip() if tag else ""

def analyze_pages(urls, base_url, timeout, delay):
    session = make_session()
    results = []
    base_host = urlparse(base_url).netloc.lower()

    for index, url in enumerate(urls, start=1):
        row = {
            "url": url, "http_status": None, "final_url": "",
            "title": "", "title_length": 0, "meta_description": "",
            "meta_description_length": 0, "h1_count": 0, "h1_text": "",
            "canonical": "", "meta_robots": "", "x_robots_tag": "",
            "images_total": 0, "images_missing_alt": 0,
            "internal_links_found": 0, "issues": []
        }
        try:
            response = session.get(url, timeout=timeout, allow_redirects=True)
            row["http_status"] = response.status_code
            row["final_url"] = response.url
            row["x_robots_tag"] = response.headers.get("X-Robots-Tag", "")
            content_type = response.headers.get("Content-Type", "").lower()

            if response.status_code >= 400:
                row["issues"].append(f"HTTP error: {response.status_code}")
            if response.url != url:
                row["issues"].append("URL redirects to a different URL")
            if "text/html" not in content_type:
                row["issues"].append("Response is not HTML; HTML checks skipped")
                results.append(row)
                time.sleep(delay)
                continue

            soup = BeautifulSoup(response.text, "html.parser")
            title_tag = soup.find("title")
            row["title"] = title_tag.get_text(" ", strip=True) if title_tag else ""
            row["title_length"] = len(row["title"])
            row["meta_description"] = _meta_content(soup, name="description")
            row["meta_description_length"] = len(row["meta_description"])
            h1s = [h.get_text(" ", strip=True) for h in soup.find_all("h1")]
            row["h1_count"] = len(h1s)
            row["h1_text"] = " | ".join(h1s[:3])
            canonical = soup.find("link", rel=lambda v: v and "canonical" in v)
            row["canonical"] = urljoin(response.url, canonical.get("href", "").strip()) if canonical and canonical.get("href") else ""
            row["meta_robots"] = _meta_content(soup, name="robots")

            images = soup.find_all("img")
            row["images_total"] = len(images)
            row["images_missing_alt"] = sum(1 for img in images if not img.has_attr("alt") or not img.get("alt", "").strip())

            internal = set()
            for a in soup.find_all("a", href=True):
                target = urljoin(response.url, a["href"].strip())
                parsed = urlparse(target)
                if parsed.scheme in ("http", "https") and parsed.netloc.lower() == base_host:
                    target = parsed._replace(fragment="").geturl()
                    internal.add(target)
            row["internal_links_found"] = len(internal)

            if not row["title"]:
                row["issues"].append("Missing title tag")
            elif row["title_length"] < 15:
                row["issues"].append("Title is very short (review manually)")
            elif row["title_length"] > 60:
                row["issues"].append("Title is longer than 60 characters (review manually)")
            if not row["meta_description"]:
                row["issues"].append("Missing meta description")
            elif row["meta_description_length"] > 160:
                row["issues"].append("Meta description is longer than 160 characters (review manually)")
            if row["h1_count"] == 0:
                row["issues"].append("Missing H1")
            elif row["h1_count"] > 1:
                row["issues"].append("Multiple H1 tags (review page structure)")
            if not row["canonical"]:
                row["issues"].append("Missing canonical link")
            if row["images_missing_alt"]:
                row["issues"].append(f"{row['images_missing_alt']} images missing alt text")
            robots_text = (row["meta_robots"] + " " + row["x_robots_tag"]).lower()
            if "noindex" in robots_text:
                row["issues"].append("Page has noindex directive; verify this is intentional")

        except RequestException as exc:
            row["issues"].append(f"Fetch failed: {exc}")
        results.append(row)
        print(f"[{index}/{len(urls)}] {url} -> {row['http_status']}")
        time.sleep(delay)
    return results
