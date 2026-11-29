# -*- coding: utf-8 -*-
"""Cross-check published Z-Library domains against the SLUM monitor.

SLUM (https://open-slum.org) is the community uptime monitor for shadow
library domains. Every main domain published on zlibnow.com must appear
there with a status that is not down. A domain that disappears from SLUM
has likely been dropped or seized (z-lib.fm disappeared in 2026-11; this
check exists to catch that case automatically).

Exit codes: 0 = all published domains are listed and not down,
1 = SLUM unreachable, empty result, or at least one domain missing/down.

z-library.ec is intentionally exempt: it is a regional (IT/FR/ES) domain
and is not part of the SLUM monitor.
"""
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SLUM_URL = "https://open-slum.org/zlibrary.html"

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

# Domains published as main access links on zlibnow.com that SLUM monitors.
# Single source of truth: tools/domains.json.
with open(os.path.join(HERE, "domains.json"), encoding="utf-8") as _f:
    REQUIRED = json.load(_f)["slum_monitored"]

BAD_STATUSES = {"down", "timeout", "unknown"}

# Each status row pairs one domain anchor with one badge. The badge must
# appear between this domain's anchor and the next domain anchor, so a
# missing badge in one row can never steal the next row's badge (the old
# single regex with re.S could cross row boundaries and mis-assign
# statuses). Non-domain anchors (e.g. the github footer) are also treated
# as boundaries, which is harmless: they end the previous search interval.
HREF = re.compile(r'href="https://([a-z0-9.-]+)/?"')
BADGE = re.compile(r'status-badge (\w+)')

TIMEOUT = 30


def parse_slum_statuses(html: str) -> dict:
    """Return {domain: status} pairing each domain with its row-local badge.

    Raises ValueError on duplicate status rows (ambiguous page markup).
    """
    hrefs = list(HREF.finditer(html))
    statuses = {}
    for i, m in enumerate(hrefs):
        domain = m.group(1).lower()
        end = hrefs[i + 1].start() if i + 1 < len(hrefs) else len(html)
        badge = BADGE.search(html, m.end(), end)
        if not badge:
            continue  # anchor without a badge carries no status information
        if domain in statuses:
            raise ValueError(f"duplicate status rows for {domain}")
        statuses[domain] = badge.group(1)
    return statuses


def fetch_slum_statuses() -> dict:
    """Return {domain: status} parsed from the SLUM Z-Library page.

    Raises ValueError on duplicate status rows (ambiguous page markup).
    """
    req = urllib.request.Request(SLUM_URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        html = resp.read().decode("utf-8", "replace")
    return parse_slum_statuses(html)


def main() -> int:
    try:
        statuses = fetch_slum_statuses()
    except Exception as e:  # network error, DNS, TLS, HTTP error
        print("FAIL  cannot reach SLUM monitor:", str(e)[:100])
        print("      URL:", SLUM_URL)
        return 1
    if not statuses:
        print("FAIL  SLUM page returned no domain/status pairs. "
              "The page layout may have changed; update the PAIR regex.")
        return 1

    failed = False
    for domain in REQUIRED:
        status = statuses.get(domain)
        if status is None:
            print("FAIL  %-22s not listed on SLUM (dropped or seized?)"
                  % domain)
            failed = True
        elif status.lower() in BAD_STATUSES:
            print("FAIL  %-22s SLUM status: %s" % (domain, status))
            failed = True
        else:
            print("OK    %-22s SLUM status: %s" % (domain, status))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
