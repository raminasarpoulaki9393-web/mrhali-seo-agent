import csv
import json
from datetime import datetime, timezone
from pathlib import Path

def write_reports(base_url, pages, link_issues, sitemap_notes):
    out = Path("reports")
    out.mkdir(exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    summary = {
        "site": base_url,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "pages_audited": len(pages),
        "pages_with_issues": sum(1 for p in pages if p["issues"]),
        "internal_link_issues": len(link_issues),
        "sitemap_notes": sitemap_notes,
        "pages": pages,
        "internal_link_issues_detail": link_issues,
    }
    json_path = out / f"audit-{timestamp}.json"
    csv_path = out / f"audit-{timestamp}.csv"
    json_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = ["url", "http_status", "title", "title_length", "meta_description",
              "meta_description_length", "h1_count", "h1_text", "canonical",
              "meta_robots", "x_robots_tag", "images_total", "images_missing_alt",
              "internal_links_found", "issues"]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for page in pages:
            row = dict(page)
            row["issues"] = " | ".join(row["issues"])
            writer.writerow({k: row.get(k, "") for k in fields})
    (out / "latest.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Reports written: {json_path} and {csv_path}")
