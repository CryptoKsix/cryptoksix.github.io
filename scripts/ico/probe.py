import urllib.request, json, gzip, time
UA={"User-Agent":"Mozilla/5.0 Chrome/131.0","Accept":"application/json","Accept-Encoding":"gzip"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return json.loads(b)
for cat in [93,48,49,128]:
  for pg in range(1,80):
    try:
        d=get(f"https://www.binance.com/bapi/composite/v1/public/cms/article/catalog/list/query?catalogId={cat}&pageNo={pg}&pageSize=50")
        arts=d["data"]["articles"]
        if not arts: break
        for a in arts:
            if "SXT" in a["title"] or "Space and Time" in a["title"] or ("Earn with" in a["title"] and "ETH" in a["title"]):
                print("HIT",cat,pg,time.strftime('%Y-%m-%d',time.gmtime((a.get("releaseDate") or 0)/1000)),a["code"],a["title"])
        if pg%20==0: print("..",cat,pg,time.strftime('%Y-%m-%d',time.gmtime((arts[-1].get("releaseDate") or 0)/1000)))
    except Exception as e: print("ERR",cat,pg,repr(e)[:100]); break
