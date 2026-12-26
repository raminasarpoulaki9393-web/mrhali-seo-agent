
import time
import requests
import xml.etree.ElementTree as ET

from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

from crawler.http import make_session


def _same_host(url, base_url):
    return (
        urlparse(url).netloc.lower()
        == urlparse(base_url).netloc.lower()
    )


def discover_urls(base_url, max_pages, timeout):

    session = make_session()

    notes = []

    robots_url = base_url + "/robots.txt"

    sitemap_candidates = [
        base_url + "/sitemap_index.xml",
        base_url + "/sitemap.xml"
    ]

    robot_parser = RobotFileParser()
    robot_parser.set_url(robots_url)

    robots_loaded = False

    # دریافت robots.txt
    try:
        r = session.get(
            robots_url,
            timeout=timeout
        )

        if r.ok:

            robot_parser.parse(r.text.splitlines())

            robots_loaded = True

            for line in r.text.splitlines():

                if line.lower().startswith("sitemap:"):

                    candidate = line.split(
                        ":",
                        1
                    )[1].strip()

                    if (
                        candidate
                        and candidate not in sitemap_candidates
                    ):
                        sitemap_candidates.insert(
                            0,
                            candidate
                        )

            notes.append(
                f"robots.txt fetched: HTTP {r.status_code}"
            )

        else:

            notes.append(
                f"robots.txt returned HTTP {r.status_code}"
            )

    except requests.RequestException as exc:

        notes.append(
            f"robots.txt fetch failed: {exc}"
        )

    # پیدا کردن URLهای Sitemap
    urls = []

    seen_sitemaps = set()

    queue = list(dict.fromkeys(sitemap_candidates))

    while queue and len(urls) < max_pages:

        sitemap_url = queue.pop(0)

        if sitemap_url in seen_sitemaps:
            continue

        seen_sitemaps.add(sitemap_url)

        try:

            response = session.get(
                sitemap_url,
                timeout=timeout
            )

            if response.status_code != 200:

                notes.append(
                    f"Sitemap unavailable: {sitemap_url} "
                    f"(HTTP {response.status_code})"
                )

                continue

            root = ET.fromstring(response.content)

            tag = root.tag.split("}")[-1].lower()

            locs = [
                el.text.strip()
                for el in root.iter()
                if (
                    el.tag.split("}")[-1].lower() == "loc"
                    and el.text
                )
            ]

            # Sitemap Index
            if tag == "sitemapindex":

                for loc in locs:

                    if loc not in seen_sitemaps:
                        queue.append(loc)

            # URL Sitemap
            else:

                for loc in locs:

                    if (
                        _same_host(loc, base_url)
                        and loc not in urls
                    ):

                        urls.append(loc)

                        if len(urls) >= max_pages:
                            break

            notes.append(
                f"Read sitemap: {sitemap_url}"
            )

        except (
            requests.RequestException,
            ET.ParseError
        ) as exc:

            notes.append(
                f"Sitemap parse/fetch failed: "
                f"{sitemap_url}: {exc}"
            )

        time.sleep(0.2)

    # رعایت قوانین robots.txt
    if robots_loaded:

        allowed_urls = [
            url
            for url in urls
            if robot_parser.can_fetch("*", url)
        ]

        skipped = len(urls) - len(allowed_urls)

        if skipped:

            notes.append(
                f"Skipped {skipped} URLs "
                f"disallowed by robots.txt"
            )

        urls = allowed_urls

    # اگر Sitemap پیدا نشد، صفحه اصلی بررسی شود
    if not urls:

        homepage = base_url + "/"

        if (
            robots_loaded
            and not robot_parser.can_fetch("*", homepage)
        ):

            notes.append(
                "Homepage is disallowed by robots.txt; "
                "no URLs audited."
            )

        else:

            urls = [homepage]

            notes.append(
                "Fallback: auditing homepage only "
                "because no sitemap URLs were discovered."
            )

    return urls[:max_pages], notes
