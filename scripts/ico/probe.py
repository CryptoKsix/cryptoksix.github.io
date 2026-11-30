import urllib.request, json, gzip, re, time
UA={"User-Agent":"Mozilla/5.0 Chrome/131.0","Accept":"application/json","Accept-Encoding":"gzip"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return json.loads(b)
hits=[]
for cat in [93,49,128,48]:
  for pg in range(1,9):
    try:
        arts=get(f"https://www.binance.com/bapi/composite/v1/public/cms/article/catalog/list/query?catalogId={cat}&pageNo={pg}&pageSize=50")["data"]["articles"]
        for a in arts:
            if re.search(r"leaderboard|simple earn|500,000|\$500K|SXT",a["title"],re.I): hits.append((cat,pg,a["code"],a["title"]))
    except Exception as e: print("ERR",cat,pg,e); break
for h in hits:
    try:
        d=get("https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode="+h[2])["data"]
        body=d.get("body") or ""
        txt=re.sub(r"\s+"," ",re.sub(r'"[a-zA-Z-]+":|[{}\[\]"]|element|span|color: rgb\([^)]*\)|text ,'," ",body))
        m=re.search(r"(Promotion|Activity|Campaign|Event) Period[^.]{0,160}",txt)
        print("HIT",h[0],h[1],time.strftime('%Y-%m-%d',time.gmtime((d.get("publishDate") or 0)/1000)),h[3][:120],"|",m.group(0)[:160] if m else "", "| SXT" if "SXT" in body else "", "| link:"+",".join(set(re.findall(r"activity/[A-Za-z0-9_/-]+",body)))[:200])
    except Exception as e: print("ERRD",h,e)
