import urllib.request, json, gzip, time
UA={"User-Agent":"Mozilla/5.0 Chrome/131.0","Accept":"application/json","Accept-Encoding":"gzip"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return json.loads(b)
for cat in [93,128,48,49,161,157,51,50]:
    for pg in range(1,6):
        try:
            d=get(f"https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId={cat}&pageNo={pg}&pageSize=20")
            for c in d["data"]["catalogs"]:
                if pg==1: print("CAT",cat,c.get("catalogName"),c.get("total"))
                for a in c.get("articles",[]):
                    if "SXT" in a["title"] or "Space and Time" in a["title"] or "trading-competition" in json.dumps(a):
                        print("  HIT",cat,pg,a["code"],time.strftime('%Y-%m-%d',time.gmtime(a["releaseDate"]/1000)),a["title"])
        except Exception as e: print("ERR",cat,pg,repr(e)[:120]); break
try:
    d=get("https://www.binance.com/bapi/composite/v1/public/cms/article/search?type=1&keyword=SXT&pageNo=1&pageSize=10")
    print("SEARCH",json.dumps(d)[:1500])
except Exception as e: print("ERRS",e)
for u in ["https://www.binance.com/bapi/growth/v1/friendly/growth-paas/resource/summary/list?resourceType=TRADING_COMPETITION","https://www.binance.com/bapi/growth/v1/public/growth-paas/activity/trading-competition/list"]:
    try: print("ACT",u,json.dumps(get(u))[:800])
    except Exception as e: print("ERRA",u,repr(e)[:150])
