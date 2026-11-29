"""
IndexNow - Submit URLs to Bing and other search engines for instant indexing.
Run after deploying changes: py indexnow.py

URLs are derived from sitemap.xml (single source of truth).
Exit codes: 0 = at least one endpoint accepted the submission,
1 = every endpoint failed (or no URLs found).
"""
import json
import os
import re
import sys
import urllib.request

API_KEY = "60a2cf10501541765be9c51c879bebd4"
HOST = "zlibnow.com"

# Resolve relative to this script so the caller's working directory does
# not matter.
SITEMAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sitemap.xml")
with open(SITEMAP, encoding="utf-8") as f:
    URLS = re.findall(r"<loc>([^<]+)</loc>", f.read())
if not URLS:
    print("[ERR] no <loc> URLs found in sitemap.xml")
    sys.exit(1)

payload = {
    "host": HOST,
    "key": API_KEY,
    "urlList": URLS,
}

endpoints = [
    f"https://api.indexnow.org/indexnow?key={API_KEY}",
    f"https://www.bing.com/indexnow?url=https://zlibnow.com/&key={API_KEY}",
]

successes = 0
for endpoint in endpoints:
    try:
        req = urllib.request.Request(
            endpoint,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        resp = urllib.request.urlopen(req, timeout=30)
        print(f"[OK] {endpoint.split('?')[0]} -> {resp.status}")
        successes += 1
    except Exception as e:
        print(f"[ERR] {endpoint.split('?')[0]} -> {e}")

print(f"Done. {successes}/{len(endpoints)} endpoints accepted.")
sys.exit(0 if successes else 1)
