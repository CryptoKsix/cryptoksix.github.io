#!/usr/bin/env python3
"""Збирає свіжі промо-акції бірж і пише data/promos.json для сторінки «Промки».

Запуск:  python3 scripts/promos/parser.py            (з кореня репозиторію)
Опції:   --only Binance,Bybit   — лише вибрані біржі (для налагодження)
         --dry                  — нічого не записувати, лише вивести підсумок
"""
import argparse
import json
import os
import sys
import traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sources import SOURCES, SOURCE_LINKS  # noqa: E402
from textutil import (TYPE_UK, classify, extract_period, extract_prize,  # noqa: E402
                      first_sentence, looks_like_promo, summary_uk, clean)

UTC = timezone.utc
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "data", "promos.json")
CACHE = os.path.join(ROOT, "data", "promos-cache.json")

MAX_DETAILS_PER_RUN = 80      # скільки нових сторінок оголошень завантажувати за раз
KEEP_NO_DEADLINE_DAYS = 10    # акції без знайденого дедлайну показуємо стільки днів від публікації
KEEP_TG_DAYS = 7              # пости з Telegram без дедлайну
KEEP_REWARDS_DAYS = 7         # «нагороди нараховано»
MAX_AGE_DAYS = 120            # старіші за це не показуємо взагалі


def iso(dt):
    return dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ") if dt else None


def parse_iso(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC) if s else None


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()
    only = {x.strip().lower() for x in args.only.split(",") if x.strip()}

    now = datetime.now(UTC)
    prev = load(OUT, {"items": [], "sources": {}})
    cache = load(CACHE, {})
    prev_by_ex = {}
    for it in prev.get("items", []):
        prev_by_ex.setdefault(it["exchange"], []).append(it)

    raw, status = [], {}
    for name, (fetch, _) in SOURCES.items():
        if only and name.lower() not in only:
            status[name] = prev.get("sources", {}).get(name, {})
            continue
        try:
            got = fetch()
            raw += got
            status[name] = {"ok": True, "count": len(got), "checked": iso(now), "link": SOURCE_LINKS[name]}
            print(f"[ok]   {name}: {len(got)} записів")
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            old = prev.get("sources", {}).get(name, {})
            status[name] = {"ok": False, "error": str(e)[:200], "checked": iso(now),
                            "last_ok": old.get("checked") if old.get("ok") else old.get("last_ok"),
                            "link": SOURCE_LINKS[name]}
            print(f"[fail] {name}: {e}")

    # «накопичувальні» джерела (Gate) і біржі, що впали, — беремо попередні записи
    keep_prev = {n for n, s in status.items() if not s.get("ok")} | {"Gate"}
    seen = {r["id"] for r in raw}
    carried = [p for n in keep_prev for p in prev_by_ex.get(n, []) if p["id"] not in seen]

    # ---- дедуплікація і фільтр «це взагалі акція?»
    uniq = {}
    for r in raw:
        if r["id"] in uniq:
            continue
        if not r.get("curated") and not looks_like_promo(r["title"], r.get("text", "")):
            continue
        uniq[r["id"]] = r
    items = list(uniq.values())

    # ---- повний текст для пошуку дедлайну (з кешем)
    need = []
    for r in items:
        c = cache.get(r["id"])
        if c:
            r.setdefault("text", c.get("text", ""))
            continue
        if r.get("end") or r.get("text"):
            continue
        detail = SOURCES[r["exchange"]][1]
        if detail:
            need.append((r, detail))
    need.sort(key=lambda x: x[0]["published"], reverse=True)
    need = need[:MAX_DETAILS_PER_RUN]

    def load_detail(pair):
        r, fn = pair
        try:
            r["text"] = fn(r) or ""
        except Exception as e:  # noqa: BLE001
            print(f"  деталі {r['id']}: {e}")
            r["text"] = ""
            r["_detail_failed"] = True

    with ThreadPoolExecutor(6) as ex:
        list(ex.map(load_detail, need))
    print(f"Завантажено деталей: {len(need)}")

    # ---- нормалізація
    out = []
    for r in items:
        text = r.get("text") or ""
        start, end = r.get("start"), r.get("end")
        if not end and text:
            s2, e2 = extract_period(text, r["published"])
            start = start or s2
            end = e2
        kind = classify(r["title"], text)
        prize = extract_prize(r["title"], text)
        desc = r.get("desc") or first_sentence(text, r["title"])
        if desc and clean(desc).lower() == clean(r["title"]).lower():
            desc = first_sentence(text, r["title"]) if text else ""
        if not r.get("_detail_failed"):
            cache[r["id"]] = {"text": text[:6000], "seen": cache.get(r["id"], {}).get("seen") or iso(now)}
        out.append({
            "id": r["id"],
            "exchange": r["exchange"],
            "title": clean(r["title"], 180),
            "type": kind,
            "type_uk": TYPE_UK[kind],
            "summary": summary_uk(kind, r["title"], text, prize),
            "excerpt": clean(desc, 240),
            "prize": prize,
            "start": iso(start),
            "deadline": iso(end),
            "published": iso(r["published"]),
            "url": r["url"],
            "via": r.get("via", "official"),
            "image": r.get("image"),
            "first_seen": cache[r["id"]]["seen"] if r["id"] in cache else iso(now),
        })
    out += carried

    # ---- свіжість
    def fresh(it):
        pub = parse_iso(it["published"])
        dl = parse_iso(it.get("deadline"))
        if pub < now - timedelta(days=MAX_AGE_DAYS):
            return False
        if dl:
            return dl >= now
        if it["type"] == "rewards":
            return pub >= now - timedelta(days=KEEP_REWARDS_DAYS)
        days = KEEP_TG_DAYS if it.get("via") == "telegram" else KEEP_NO_DEADLINE_DAYS
        return pub >= now - timedelta(days=days)

    out = [it for it in out if fresh(it)]
    for it in out:
        st, dl = parse_iso(it.get("start")), parse_iso(it.get("deadline"))
        it["status"] = ("upcoming" if st and st > now else
                        "ending" if dl and dl - now < timedelta(days=3) else "active")
    out.sort(key=lambda it: it["published"], reverse=True)

    # кеш: прибираємо записи, яких давно немає
    alive = {it["id"] for it in out} | set(uniq)
    cache = {k: v for k, v in cache.items()
             if k in alive or (parse_iso(v.get("seen")) or now) > now - timedelta(days=60)}

    data = {"generated": iso(now), "count": len(out), "sources": status, "items": out}

    by_ex = {}
    for it in out:
        by_ex[it["exchange"]] = by_ex.get(it["exchange"], 0) + 1
    with_dl = sum(1 for it in out if it.get("deadline"))
    print(f"Разом акцій: {len(out)} (з дедлайном: {with_dl}) → {by_ex}")

    if args.dry:
        for it in out[:40]:
            print(f"  {it['exchange']:8} {it['type']:11} {str(it['deadline'])[:16]:16} {it['prize'] or '':>14}  {it['title'][:80]}")
        return

    def strip_volatile(d):
        d = json.loads(json.dumps(d))
        d.pop("generated", None)
        for s in d.get("sources", {}).values():
            s.pop("checked", None)
        return d

    prev_gen = parse_iso(prev.get("generated"))
    if strip_volatile(data) == strip_volatile(prev) and prev_gen and now - prev_gen < timedelta(hours=6):
        print("Змін немає.")
        return
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, separators=(",", ":"))
    print("Записано", OUT)


if __name__ == "__main__":
    main()
