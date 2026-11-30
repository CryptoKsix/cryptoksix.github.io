import urllib.request, json, gzip, re
UA={"User-Agent":"Mozilla/5.0 Chrome/131.0","Accept":"application/json","Accept-Encoding":"gzip"}
def get(u):
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25); b=r.read()
    if r.headers.get("Content-Encoding")=="gzip": b=gzip.decompress(b)
    return json.loads(b)
import time
for code in ["a1a0d0d5212a4ecf980caaaebb04173b","bfbd7302d6fb495bba1258498df889a9"]:
    d=get("https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode="+code)["data"]
    body=d.get("body") or ""
    txt=re.sub(r"\s+"," ",re.sub(r'"[a-z]+":|[{}\[\]"]'," ",body))
    print("ART",d.get("title"),time.strftime('%Y-%m-%d',time.gmtime((d.get("publishDate") or d.get("releaseDate") or 0)/1000)))
    m=re.search(r"(Promotion|Activity|Campaign) Period[^.]{0,200}",txt); print("  PERIOD",m.group(0) if m else txt[:600])
    print("  LINKS",re.findall(r"https://www\.binance\.com/[^\s\"\\]*activity[^\s\"\\]*",body)[:5])
