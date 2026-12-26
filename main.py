from crawler.sitemap import discover_urls
from crawler.page_analyzer import analyze_pages
from crawler.link_checker import check_internal_links
from crawler.report import write_reports
from config import BASE_URL, MAX_PAGES, REQUEST_DELAY, TIMEOUT

def main():
    print(f"Starting read-only SEO audit for {BASE_URL}")
    urls, sitemap_notes = discover_urls(BASE_URL, MAX_PAGES, TIMEOUT)
    if not urls:
        raise SystemExit("No URLs found. Check sitemap.xml / robots.txt and BASE_URL.")
    pages = analyze_pages(urls, BASE_URL, TIMEOUT, REQUEST_DELAY)
    link_issues = check_internal_links(pages, BASE_URL, TIMEOUT, REQUEST_DELAY)
    write_reports(BASE_URL, pages, link_issues, sitemap_notes)
    print(f"Finished. Audited {len(pages)} pages; found {len(link_issues)} internal link issues.")

if __name__ == "__main__":
    main()
