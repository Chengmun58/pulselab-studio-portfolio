import json
import sys
import urllib.request
from datetime import datetime, timezone

CHECKS = [
    ("Portfolio Home", "https://chengmun58.github.io/pulselab-studio-portfolio/", "HEAD"),
    ("Actor #1 Store (Crypto Arb)", "https://apify.com/pulselabbbb/crypto-funding-arbitrage-scanner", "HEAD"),
    ("Actor #2 Store (Yahoo Backtest)", "https://apify.com/pulselabbbb/global-macro-momentum-scanner", "HEAD"),
    ("Actor #3 Store (Remote Bounty)", "https://apify.com/pulselabbbb/global-remote-bounty-radar", "HEAD"),
    ("Actor #4 Store (SEO Contact)", "https://apify.com/pulselabbbb/website-seo-tech-contact-auditor", "HEAD"),
    ("Actor #5 Store (News Sentiment)", "https://apify.com/pulselabbbb/global-rss-news-sentiment-monitor", "HEAD"),
    ("Upstream: Hyperliquid API", "https://api.hyperliquid.xyz/info", "POST_HL"),
    ("Upstream: Polymarket Gamma", "https://gamma-api.polymarket.com/markets?active=true&closed=false&limit=1", "GET"),
    ("Upstream: Kalshi Trade v2", "https://api.elections.kalshi.com/trade-api/v2/events?status=open&limit=1", "GET"),
    ("Upstream: Remotive Jobs", "https://remotive.com/api/remote-jobs?limit=1", "GET"),
    ("Upstream: IANA RDAP", "https://rdap.org/domain/stripe.com", "GET"),
    ("Upstream: Cloudflare DoH", "https://cloudflare-dns.com/dns-query?name=stripe.com&type=A", "DOH"),
]

results = []
failed = []
for name, url, mode in CHECKS:
    try:
        headers = {"User-Agent": "PulseLabStudioMonitor/1.0"}
        data = None
        method = "GET"
        if mode == "HEAD":
            method = "HEAD"
        elif mode == "POST_HL":
            method = "POST"
            headers["Content-Type"] = "application/json"
            data = b'{"type":"metaAndAssetCtxs"}'
        elif mode == "DOH":
            headers["Accept"] = "application/dns-json"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=15) as r:
            ok = 200 <= r.status < 400
            results.append({"name": name, "status": r.status, "ok": ok})
            if not ok:
                failed.append(f"{name}: HTTP {r.status}")
    except Exception as e:
        results.append({"name": name, "status": 0, "ok": False, "error": str(e)[:120]})
        failed.append(f"{name}: {str(e)[:120]}")

report = {
    "checkedAtUtc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "totalChecks": len(results),
    "passed": len(results) - len(failed),
    "allOperational": len(failed) == 0,
    "checks": results,
}
with open("status.json", "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
    f.write("\n")

print(f"Health check: {report['passed']}/{report['totalChecks']} operational")
for r in results:
    mark = "OK" if r["ok"] else "FAIL"
    print(f"  [{mark}] {r['name']} ({r['status']})")

if failed:
    print("FAILURES:", failed)
    sys.exit(1)
