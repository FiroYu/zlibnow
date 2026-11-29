#!/usr/bin/env python3
"""Single source of truth for the 10 language pages.

Page structure lives in TEMPLATE below; all per-language text lives in
pages_data/<lang>.json (one JSON string per generated line, keyed by the
English line number).

Edit either, then regenerate all pages from the repo root:

    py tools/build_pages.py

Verify committed pages match the generator (CI drift guard, changes nothing):

    py tools/build_pages.py --check

A {{Lnnn}} placeholder stands for line n of the generated page. If a
language's JSON lacks that key the line is omitted entirely (used where
only the root page has content, e.g. the legacy ?lang= redirect script).
"""

import base64
import datetime
import hashlib
import json
import os
import re
import sys
from urllib.parse import urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LANGS = ["en", "zh", "es", "fr", "de", "it", "ja", "ko", "ru", "ar"]
PLACEHOLDER = re.compile(r"^\{\{(L\d{3})\}\}$")

TEMPLATE = r"""<!DOCTYPE html>
{{L002}}
<head>
{{L004}}
{{L005}}
{{L006}}
{{L007}}
{{L008}}
{{L009}}
{{L010}}
{{L011}}
{{L012}}
{{L013}}
{{L014}}
    <meta charset="UTF-8">
    <!-- Analytics slot (no-cookie only): paste your provider snippet here,
         then run `py tools/build_pages.py`. See README "Analytics". -->

    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="theme-color" content="#FAFEFF">
    <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
    <link rel="icon" href="/assets/favicon.ico" sizes="32x32">
    <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
{{L030}}
{{L031}}
    <meta name="robots" content="index, follow">
{{L034}}
    <!-- hreflang tags for international SEO -->
        <link rel="alternate" hreflang="en" href="https://zlibnow.com/">
    <link rel="alternate" hreflang="zh" href="https://zlibnow.com/zh/">
    <link rel="alternate" hreflang="es" href="https://zlibnow.com/es/">
    <link rel="alternate" hreflang="fr" href="https://zlibnow.com/fr/">
    <link rel="alternate" hreflang="de" href="https://zlibnow.com/de/">
    <link rel="alternate" hreflang="it" href="https://zlibnow.com/it/">
    <link rel="alternate" hreflang="ja" href="https://zlibnow.com/ja/">
    <link rel="alternate" hreflang="ko" href="https://zlibnow.com/ko/">
    <link rel="alternate" hreflang="ru" href="https://zlibnow.com/ru/">
    <link rel="alternate" hreflang="ar" href="https://zlibnow.com/ar/">
    <link rel="alternate" hreflang="x-default" href="https://zlibnow.com/">
    <!-- Open Graph tags -->
{{L048}}
{{L049}}
{{L050}}
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="ZLibNow">
{{L053}}
    <!-- Twitter Card tags -->
    <meta name="twitter:card" content="summary_large_image">
{{L056}}
{{L057}}
    <meta name="twitter:site" content="@zlibnow">
    <!-- JSON-LD Structured Data -->
    <script type="application/ld+json">
{
    "@context": "https://schema.org",
    "@type": "WebSite",
    "name": "ZLibNow",
{{L065}}
{{L086}}
{{L067}}
}
    </script>
    <script type="application/ld+json">
{
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "mainEntity": [
        {
            "@type": "Question",
{{L077}}
            "acceptedAnswer": {
                "@type": "Answer",
{{L080}}
            }
        },
        {
            "@type": "Question",
{{L085}}
            "acceptedAnswer": {
                "@type": "Answer",
{{L088}}
            }
        },
        {
            "@type": "Question",
{{L093}}
            "acceptedAnswer": {
                "@type": "Answer",
{{L096}}
            }
        },
        {
            "@type": "Question",
{{L101}}
            "acceptedAnswer": {
                "@type": "Answer",
{{L104}}
            }
        },
        {
            "@type": "Question",
{{L109}}
            "acceptedAnswer": {
                "@type": "Answer",
{{L112}}
            }
        }
    ]
}
    </script>
    <!-- OG Image -->
    <meta property="og:image" content="https://zlibnow.com/og-image.png">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta name="twitter:image" content="https://zlibnow.com/og-image.png">
    <!-- Preload the title font (latin subset covers "ZLibNow" on every page,
         CJK falls back to system fonts via unicode-range). -->
    <link rel="preload" href="/assets/fonts/space-grotesk-latin.woff2" as="font" type="font/woff2" crossorigin>
{{L123}}
</head>
<body>
        <!-- WeChat Browser Overlay -->
    <div class="wechat-overlay" id="wechatOverlay" role="dialog" aria-modal="true" aria-labelledby="wechatTitle">
        <div class="wechat-card">
            <div class="arrow"></div>
{{L130}}
{{L131}}
            <ol class="steps">
{{L133}}
{{L134}}
            </ol>
{{L136}}
        </div>
    </div>

<div class="container">
        <main>
                <div class="lang-switcher">
            <select aria-label="Select language">
{{L144}}
{{L145}}
{{L146}}
{{L147}}
{{L148}}
{{L149}}
{{L150}}
{{L151}}
{{L152}}
{{L153}}
            </select>
        </div>
        <header>
            <h1>ZLibNow</h1>
{{L158}}
        </header>

        <!-- Browser Access -->
        <div class="section">
{{L163}}
            <div class="links">
                <a href="https://z-library.sk/" target="_blank" rel="noopener noreferrer">z-library.sk</a>
                <a href="https://1lib.sk/" target="_blank" rel="noopener noreferrer">1lib.sk</a>
                <a href="https://z-lib.sk/" target="_blank" rel="noopener noreferrer">z-lib.sk</a>
            </div>
            <div class="links full">
{{L172}}
{{L173}}
            </div>
{{L175}}
        </div>

        <!-- Tor Access -->
        <div class="section">
{{L180}}
            <p class="tor-intro">
{{L182}}
            </p>
{{L184}}
{{L185}}
        </div>

        <!-- Apps & Telegram -->
        <div class="section">
{{L190}}
            <div class="app-links">
{{L192}}
{{L193}}
            </div>
            <div class="table-wrap">
            <table>
                <thead>
                    <tr>
{{L199}}
{{L200}}
                    </tr>
                </thead>
                <tbody>
                    <tr>
{{L205}}
                        <td>5</td>
                    </tr>
                    <tr>
{{L209}}
                        <td>10</td>
                    </tr>
                    <tr>
{{L213}}
                        <td>20</td>
                    </tr>
                </tbody>
            </table>
            </div>
{{L219}}
        </div>

        <!-- Warning -->
        <div class="warning">
{{L224}}
{{L225}}
            <div class="fake-list">
                <code>z-lib.io</code>
                <code>z-lib.id</code>
                <code>zlibrary.to</code>
            </div>
{{L231}}
        </div>

        <!-- How-To Guide -->
        <div class="section">
{{L236}}
            <div class="howto-steps">
                <div class="howto-step">
{{L239}}
                </div>
                <div class="howto-step">
{{L242}}
                </div>
                <div class="howto-step">
{{L245}}
                </div>
                <div class="howto-step">
{{L248}}
                </div>
            </div>
        </div>

        <!-- Safety Tips -->
        <div class="section">
{{L255}}
            <ul class="safety-list">
{{L257}}
{{L258}}
{{L259}}
{{L260}}
{{L261}}
            </ul>
        </div>

        <!-- FAQ -->
        <div class="section">
{{L267}}
            <div class="faq-item">
{{L269}}
{{L270}}
            </div>
            <div class="faq-item">
{{L273}}
{{L274}}
            </div>
            <div class="faq-item">
{{L277}}
{{L278}}
            </div>
            <div class="faq-item">
{{L281}}
{{L282}}
            </div>
            <div class="faq-item">
{{L285}}
{{L286}}
            </div>
        </div>

        </main>
        <footer>
            <p><a href="https://zlibnow.com/" target="_blank" rel="noopener noreferrer">zlibnow.com</a></p>
{{L293}}
        </footer>
    </div>

{{L297}}

</body></html>
"""

PLACEHOLDER_KEYS = [PLACEHOLDER.match(l).group(1) for l in TEMPLATE.split("\n") if PLACEHOLDER.match(l)]


def render(lang, data):
    out = []
    for line in TEMPLATE.split("\n"):
        m = PLACEHOLDER.match(line)
        if m:
            value = data.get(m.group(1))
            if value is not None:
                out.append(value)
        else:
            out.append(line)
    return "\n".join(out)


CSP_META = ('<meta http-equiv="Content-Security-Policy" '
            'content="default-src \'self\'; script-src \'self\' {hashes}; '
            'style-src \'self\'; img-src \'self\' data:; font-src \'self\'; '
            'object-src \'none\'; base-uri \'self\'; form-action \'none\'; '
            'frame-src \'none\'">')


def apply_csp(html):
    """Inject a CSP meta tag allowing exactly this render's inline scripts.

    GitHub Pages cannot set HTTP response headers, so the policy ships as a
    <meta> tag. Every bare <script> block in the rendered page (today only
    the ?lang= redirect) is hashed per the CSP spec and allowed explicitly;
    JSON-LD data blocks carry a type attribute, never execute and need no
    entry. The hash is recomputed on every build, so edited inline scripts
    cannot silently break the policy. The meta is placed right after <head>
    so the policy is parsed before any executable element; a meta CSP only
    governs content that follows it.
    """
    hashes = []
    for m in re.finditer(r"<script>(.*?)</script>", html, re.S):
        digest = hashlib.sha256(m.group(1).encode("utf-8")).digest()
        hashes.append("'sha256-" + base64.b64encode(digest).decode() + "'")
    meta = CSP_META.format(hashes=" ".join(hashes))
    return html.replace("<head>\n", "<head>\n" + meta + "\n", 1)


def render_page(lang):
    """Load one language's data and return its rendered HTML."""
    with open(os.path.join(HERE, "pages_data", lang + ".json"), encoding="utf-8") as f:
        data = json.load(f)
    if lang == "en":
        missing = [k for k in PLACEHOLDER_KEYS if k not in data]
        assert not missing, ("en data missing keys", missing)
    return render(lang, data)


def rel_to_url(rel):
    if rel == "index.html":
        return "https://zlibnow.com/"
    return "https://zlibnow.com/" + rel.split("/")[0] + "/"


def refresh_sitemap_lastmod(changed_rels):
    """Stamp <lastmod> only for URLs whose page content changed this build.

    Per-page stamping keeps lastmod meaningful when only one locale's data
    changes. Idempotent: dates that already match are left untouched.
    """
    if not changed_rels:
        print("sitemap: no pages changed, lastmod untouched")
        return
    path = os.path.join(ROOT, "sitemap.xml")
    with open(path, encoding="utf-8") as f:
        xml = f.read()
    today = datetime.date.today().isoformat()
    stamped = 0
    for rel in sorted(changed_rels):
        url = rel_to_url(rel)
        new_xml, n = re.subn(
            "(" + re.escape(url) + r"</loc>\s*<lastmod>)[^<]*(</lastmod>)",
            r"\g<1>" + today + r"\g<2>", xml)
        if n:
            xml = new_xml
            stamped += n
    if stamped == 0:
        print("sitemap: no matching <lastmod> entries found, left unchanged")
        return
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(xml)
    print("sitemap lastmod ->", today, "(" + str(stamped), "changed urls)")


def check_mode():
    """Verify committed pages match the generator (drift guard).

    Also checks that every absolute http(s) link on every page points at a
    host from tools/domains.json (plus torproject.org), and that every
    published browser/regional/onion URL appears on the English page — so a
    stale or mistyped link cannot go unmonitored by the CI checkers, which
    build their target lists from the same manifest.

    Exit codes: 0 = all pages byte-identical to a fresh render, JSON-LD
    parses, links consistent with the manifest; 1 = any violation.
    """
    with open(os.path.join(HERE, "domains.json"), encoding="utf-8") as f:
        manifest = json.load(f)
    manifest_urls = (manifest["browser"] + manifest["regional"]
                     + manifest["tools"] + manifest["onion"])
    allowed_hosts = {urlsplit(u).netloc.lower() for u in manifest_urls}
    allowed_hosts.update({"torproject.org", "www.torproject.org",
                          "zlibnow.com", "www.zlibnow.com"})
    required_hrefs = [f'href="{u}"' for u in manifest_urls]

    problems = []
    for lang in LANGS:
        rel = "index.html" if lang == "en" else lang + "/index.html"
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            current = f.read()
        html = apply_csp(render_page(lang))
        if html != current:
            problems.append(rel + ": differs from generator output")
        for i, m in enumerate(re.finditer(
                r"<script type=\"application/ld\+json\">(.*?)</script>",
                current, re.S)):
            try:
                json.loads(m.group(1))
            except ValueError as e:
                problems.append(f"{rel}: JSON-LD block {i + 1} invalid: {e}")
        for m in re.finditer(r'href="(https?://[^"]+)"', current):
            host = urlsplit(m.group(1)).netloc.lower()
            if host not in allowed_hosts:
                problems.append(f"{rel}: external link to "
                                f"unlisted host {host}: {m.group(1)}")
    en_rel = "index.html"
    with open(os.path.join(ROOT, en_rel), encoding="utf-8") as f:
        en_html = f.read()
    for href in required_hrefs:
        if href not in en_html:
            problems.append(f"{en_rel}: manifest URL missing from page: "
                            + href)
    if problems:
        for p in problems:
            print("CHECK FAIL", p)
        return 1
    print("check ok:", len(LANGS), "pages match generator, JSON-LD valid, "
          "links consistent with manifest")
    return 0


def main(argv):
    if "--check" in argv:
        return check_mode()
    changed = []
    for lang in LANGS:
        html = apply_csp(render_page(lang))
        rel = "index.html" if lang == "en" else lang + "/index.html"
        path = os.path.join(ROOT, rel)
        with open(path, encoding="utf-8") as f:
            previous = f.read()
        if html != previous:
            with open(path, "w", encoding="utf-8", newline="") as f:
                f.write(html)
            changed.append(rel)
            print("wrote", rel, len(html), "bytes")
        else:
            print("unchanged", rel)
    refresh_sitemap_lastmod(changed)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
