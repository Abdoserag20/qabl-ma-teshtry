#!/usr/bin/env python3
"""Check Amazon.eg availability for every verified ASIN in data/affiliate.json.

Updates, per item: available (true/false/null), availability_checked_at, and buy_enabled
(= asin_verified and available). A model whose listing is out of stock keeps its page but
loses the button and shows a one-line note instead; when it comes back the next run turns
the button on again. Nothing is guessed: an unreadable page leaves the previous value and
marks the check as failed.

Usage:
  python3 scripts/check_availability.py            # update the file
  python3 scripts/check_availability.py --dry-run  # report only
"""
import datetime, json, os, re, sys, time, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "affiliate.json")
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
# Availability is read from the buy-box, never from a whole-page keyword scan:
# "Currently unavailable" also appears in variant pickers and recommendation blocks on
# pages that are perfectly in stock. Amazon marks a dead listing with id="outOfStock"
# and with an availability block whose text starts with "Currently unavailable".
UNAVAILABLE_MARKERS = ("currently unavailable", "غير متوفر", "غير متاح")


def parse_available(html):
    low = html.lower()
    if 'id="outofstock"' in low:
        return False
    m = re.search(r'id="availability"(.{0,1200})', html, re.S)
    if m:
        text = re.sub(r"<[^>]+>", " ", m.group(1))
        text = re.sub(r"\s+", " ", text).strip().lower()
        if any(text.startswith(mk) or (" " + mk) in text[:160] for mk in UNAVAILABLE_MARKERS):
            return False
        if text:
            return True
    # no availability block: fall back to the buy-box buttons
    return ('id="add-to-cart-button"' in low) or ("see all buying options" in low)


def fetch(asin, tag):
    url = "https://www.amazon.eg/dp/%s" % asin + ("?tag=%s" % tag if tag else "")
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml",
        "Accept-Language": "en-US,en;q=0.9,ar;q=0.8",
    })
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read().decode("utf-8", "replace")


def main():
    dry = "--dry-run" in sys.argv
    data = json.load(open(DATA, encoding="utf-8"))
    tag = data.get("tag", "")
    today = datetime.date.today().isoformat()
    changed, failed = [], []
    # one HTTP request per ASIN: the same listing can back several pages (product page + guides)
    cache = {}
    done = 0
    for it in data["items"]:
        verified = it.get("status") == "verified" and bool(it.get("asin"))
        it["asin_verified"] = verified
        if not verified:
            it["available"] = None
            it["buy_enabled"] = False
            continue
        if it["asin"] not in cache:
            time.sleep(0.7)  # pace requests: Amazon starts returning 503 on bursts
            try:
                cache[it["asin"]] = ("ok", parse_available(fetch(it["asin"], tag)))
            except Exception as e:
                cache[it["asin"]] = ("err", str(e)[:60])
        state, payload = cache[it["asin"]]
        if state == "err":
            failed.append((it["asin"], payload))
            continue
        available = payload
        before = it.get("available")
        it["available"] = available
        it["availability_checked_at"] = today
        it["buy_enabled"] = bool(available)
        if before is not None and before != available:
            changed.append((it["asin"], it["model"], "back in stock" if available else "out of stock"))
        done += 1
        if not dry and done % 10 == 0:
            # checkpoint: a timeout mid-run must not throw away the checks already done
            with open(DATA, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=1)
    data["availability_checked_at"] = today
    data["counts"] = {
        "buy_enabled": sum(1 for i in data["items"] if i.get("buy_enabled")),
        "out_of_stock": sum(1 for i in data["items"] if i.get("asin_verified") and i.get("available") is False),
        "total": len(data["items"]),
    }
    if not dry:
        with open(DATA, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
    for it in data["items"]:
        if it.get("asin_verified"):
            state = "available" if it.get("available") else ("unavailable" if it.get("available") is False else "unknown")
            print("%-14s %-22s %s" % (it["asin"], it["model"][:22], state))
    print("changed: %d | failed: %d | buy_enabled: %d" % (len(changed), len(failed), data["counts"]["buy_enabled"]))
    for c in changed:
        print("  change:", c)
    for f in failed:
        print("  failed:", f)


if __name__ == "__main__":
    main()
