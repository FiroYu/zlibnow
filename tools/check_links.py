# -*- coding: utf-8 -*-
"""Verify that every link published on zlibnow.com is alive.

Exit codes: 0 = all OK/warn, 1 = at least one FAIL.
Rules:
  OK   : HTTP < 400 (3xx anti-bot challenge loops count as alive)
  WARN : 403/429 — geo/bot block; may still work for real users, human review
         connection reset for hosts in RESET_TOLERANT (WAF blocks CI IPs)
  FAIL : 5xx, 404, timeouts, other connection errors
Onion links cannot be checked from CI (no Tor) and are intentionally omitted.
"""
import sys
import urllib.error
import json
import os
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

# Single source of truth for published domains (see tools/domains.json).
with open(os.path.join(HERE, "domains.json"), encoding="utf-8") as _f:
    MANIFEST = json.load(_f)

LINKS = MANIFEST["browser"] + MANIFEST["regional"] + MANIFEST["tools"]

# A check passes only when the final response comes from the expected host
# or from another published host. A seized or parked domain that redirects
# visitors elsewhere therefore FAILs instead of looking alive.
OFFICIAL_HOSTS = {
    urllib.parse.urlsplit(u).netloc.lower()
    for u in MANIFEST["browser"] + MANIFEST["regional"] + MANIFEST["tools"]
}

# DiamWall (the WAF in front of these hosts) resets TCP connections from
# cloud-provider IP ranges, including GitHub Actions runners, while real
# browsers get HTTP 200 (verified 2026-11-03 via a browser fetch). Treat
# connection resets on these hosts as WARN so the daily cron does not fail
# on a false positive; DNS errors, timeouts and 5xx still FAIL.
RESET_TOLERANT = {
    "https://z-library.sk/",
}

TIMEOUT = 20
ATTEMPTS = 2


def _registrable(host: str) -> str:
    """Approximate registrable domain as the last two labels.

    Good enough for the hosts in domains.json; none of them use
    multi-label public suffixes like co.uk.
    """
    parts = host.split(".")
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def check(url: str) -> tuple[str, str]:
    """Return (status, detail): status in OK / WARN / FAIL."""
    last_err = ""
    for attempt in range(1, ATTEMPTS + 1):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        final_host = None  # set only when a response object is returned
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                code = resp.code
                resp_url = resp.geturl()
                final_host = urllib.parse.urlsplit(resp_url).netloc.lower()
        except urllib.error.HTTPError as e:
            code = e.code
            last_err = f"HTTP {e.code}"
        except Exception as e:  # timeout, DNS, TLS, reset...
            code = None
            last_err = str(e)[:80]

        if code is None:
            if attempt < ATTEMPTS:
                continue
            if url in RESET_TOLERANT and "Connection reset" in last_err:
                return "WARN", "connection reset (WAF blocks CI IPs — verify in a real browser)"
            return "FAIL", last_err
        if code < 400:
            if final_host is not None:
                final_scheme = urllib.parse.urlsplit(resp_url).scheme.lower()
                if final_scheme != "https":
                    return "FAIL", f"downgraded to {final_scheme}:// at " \
                                   f"{final_host}"
                expected_host = urllib.parse.urlsplit(url).netloc.lower()
                same_org = final_host == expected_host or final_host.endswith(
                    "." + _registrable(expected_host))
                if not same_org and final_host not in OFFICIAL_HOSTS:
                    return "FAIL", f"redirected to untrusted host {final_host}"
            return "OK", f"HTTP {code}"
        if code in (403, 429):
            return "WARN", f"HTTP {code} (geo/bot block — verify in a real browser)"
        if attempt < ATTEMPTS:
            continue
        return "FAIL", f"HTTP {code}"
    return "FAIL", last_err  # unreachable


def main() -> int:
    failures = 0
    warnings = 0
    print(f"{'STATUS':6} {'DETAIL':<50} URL")
    for url in LINKS:
        status, detail = check(url)
        if status == "FAIL":
            failures += 1
        elif status == "WARN":
            warnings += 1
        print(f"{status:6} {detail:<50} {url}")

    print(f"\n{len(LINKS)} checked: {failures} fail, {warnings} warn")
    if failures:
        print("ACTION: remove or re-verify the failed links on the site.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
