import time
from urllib.parse import urlparse, urldefrag
from requests import RequestException
from crawler.http import make_session

def check_internal_links(pages, base_url, timeout, delay):
    session = make_session()
    host = urlparse(base_url).netloc.lower()
    targets = set()
    # Re-fetch audited pages to extract links; cap total unique targets for a safe first run.
    for page in pages:
        if not page.get("final_url") or (page.get("http_status") or 0) >= 400:
            continue
        try:
            from bs4 import BeautifulSoup
            r = session.get(page["final_url"], timeout=timeout)
            if "text/html" not in r.headers.get("Content-Type", "").lower():
                continue
            soup = BeautifulSoup(r.text, "html.parser")
            for a in soup.find_all("a", href=True):
                target = urldefrag(a["href"].strip())[0]
                from urllib.parse import urljoin
                target = urljoin(r.url, target)
                parsed = urlparse(target)
                if parsed.scheme in ("http", "https") and parsed.netloc.lower() == host:
                    targets.add(target)
                if len(targets) >= 300:
                    break
        except RequestException:
            pass
        if len(targets) >= 300:
            break

    issues = []
    for i, url in enumerate(sorted(targets), start=1):
        try:
            response = session.head(url, timeout=timeout, allow_redirects=True)
            if response.status_code in (403, 405, 501):
                response = session.get(url, timeout=timeout, allow_redirects=True, stream=True)
            if response.status_code >= 400:
                issues.append({"url": url, "status": response.status_code, "issue": "Internal link returns HTTP error"})
        except RequestException as exc:
            issues.append({"url": url, "status": None, "issue": f"Request failed: {exc}"})
        if i % 25 == 0:
            print(f"Checked {i}/{len(targets)} internal links")
        time.sleep(delay)
    return issues
